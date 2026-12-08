"""Account 的 Cloudflare 驗證處理：偵測、暫停、自動重整一次與通過後接續。只讀頁面，不點擊驗證。"""
import asyncio
from cloudflare_pause import requires_cloudflare_verification
from playwright.async_api import Error as PlaywrightError
from urllib.parse import urlparse
from kuji_site import CLOUDFLARE_PAUSE_NOTE, CLOUDFLARE_RELOAD_CHECKS, CLOUDFLARE_RELOAD_NOTE, CLOUDFLARE_WATCH_SECONDS, CloudflarePaused, DETAIL_PATH, LIST_PATH, now


class CloudflareMixin:
    def check_cloudflare(self, text='', response=None, headers=None):
        headers = headers if headers is not None else getattr(response, 'headers', None)
        if not requires_cloudflare_verification(text, headers):
            return
        if not self.cloudflare_paused:
            # Only plain list watching or a queue that has not reached the turn may reload;
            # the site forbids reloading on the turn/order pages. One try per 5 minutes.
            resume = {'watching':'watch', 'waiting':'queue'}.get(self.phase)
            if not resume and self.reattach_mode == 'watch' and self.phase in {'idle', 'closed'}:
                resume = 'watch'   # Reattaching a list watch after a restart; queues keep the old rule.
            self.cloudflare_resume = resume
            reload = bool(resume) and now() - self.cloudflare_reload_at >= 300000
            self.cloudflare_paused = True
            self.entry_pending = False
            self.cancel.set()
            self.phase = 'uncertain' if self.target else 'idle'
            if reload:
                self.cloudflare_reload_at = now()
                self.note = CLOUDFLARE_RELOAD_NOTE
            else:
                self.pause_for_cloudflare(persist=False)
            if resume:
                self.cloudflare_task = asyncio.get_running_loop().create_task(
                    self.recover_after_cloudflare(resume, reload))
            self.persist()
            self.event(self.note)
        raise CloudflarePaused(self.note)

    def pause_for_cloudflare(self, persist=True):
        self.note = CLOUDFLARE_PAUSE_NOTE
        if persist:
            self.persist()
            self.event(self.note)

    def cloudflare_page(self):
        page = self.page
        if (not page or page.is_closed() or urlparse(page.url).netloc != 'on-line.1kuji.com'
                or urlparse(page.url).path not in {LIST_PATH, DETAIL_PATH}):
            return None
        return page

    async def resume_after_cloudflare(self, resume):
        if resume == 'queue':
            await self.inspect_current()
        else:
            await self.start(self.config)
        if self.cloudflare_paused:
            raise CloudflarePaused('接續時仍需驗證')

    async def recover_after_cloudflare(self, resume, reload):
        """Only for list watching or a queue before the turn (never the turn/order pages).
        Press F5 once like the person would and give the site's own check up to ~60 s;
        only then notify. After the notice keep reading the page (never clicking) for
        5 minutes and resume once if the challenge is gone."""
        try:
            if reload:
                try:
                    await asyncio.sleep(3)
                    async with self.lock:
                        if not self.cloudflare_paused or self.note != CLOUDFLARE_RELOAD_NOTE:
                            return  # The person already acted (inspect, restart, stop).
                        page = self.cloudflare_page()
                        if page is None:
                            raise CloudflarePaused('頁面不在選箱或箱頁')
                        self.event('Cloudflare 驗證：自動重新整理一次')
                        await page.reload(wait_until='domcontentloaded', timeout=20000)
                        for _ in range(CLOUDFLARE_RELOAD_CHECKS):
                            await asyncio.sleep(2)
                            if not requires_cloudflare_verification(await page.inner_text('body')):
                                break
                        else:
                            raise CloudflarePaused('重新整理後仍需驗證')
                        await self.resume_after_cloudflare(resume)
                        self.event('Cloudflare 驗證已自動通過，已接續原本工作')
                        return
                except asyncio.CancelledError:
                    raise
                except Exception as error:
                    if self.note != CLOUDFLARE_RELOAD_NOTE and not isinstance(error, CloudflarePaused):
                        return
                    self.cloudflare_paused = True
                    if self.phase not in {'idle', 'uncertain'}:
                        self.phase = 'uncertain' if self.target else 'idle'
                    self.pause_for_cloudflare()
            await self.watch_cloudflare_cleared(resume)
        except asyncio.CancelledError:
            raise
        except Exception:
            pass
        finally:
            if self.cloudflare_task is asyncio.current_task():
                self.cloudflare_task = None

    async def watch_cloudflare_cleared(self, resume):
        # No time limit: monitoring only pauses when the person presses stop (T-025 follow-up).
        while not self.manager.shutting_down:
            await asyncio.sleep(CLOUDFLARE_WATCH_SECONDS)
            if not self.cloudflare_paused or self.note != CLOUDFLARE_PAUSE_NOTE:
                return  # The person already acted (inspect, restart, stop, start).
            page = self.cloudflare_page()
            if page is None:
                continue
            try:
                if requires_cloudflare_verification(await page.inner_text('body')):
                    continue
            except PlaywrightError:
                continue  # Mid-reload; read again next round.
            async with self.lock:
                if (not self.cloudflare_paused or self.note != CLOUDFLARE_PAUSE_NOTE
                        or self.cloudflare_page() is None):
                    return
                self.event('Cloudflare 驗證畫面已消失，自動重新查看並接續一次')
                try:
                    await self.resume_after_cloudflare(resume)
                    failed = False
                except Exception as error:
                    failed = True
                    self.cloudflare_paused = True
                    if self.phase not in {'idle', 'uncertain'}:
                        self.phase = 'uncertain' if self.target else 'idle'
                    self.note = CLOUDFLARE_PAUSE_NOTE
                    self.persist()
                    self.event('自動接續未完成，1 分鐘後再試：'+str(error)[:160])
                else:
                    self.event('Cloudflare 驗證已通過，已接續原本工作')
            if not failed:
                return
            await asyncio.sleep(60)  # Outside the lock, so the person's buttons still work.

    def reload_allowed(self):
        """Phone 重整 (F5): a box page while queued, idle, or held by a Cloudflare check (1.5.59).

        Never on the turn or order pages (the site forbids reloading there) and never mid-operation.
        A Cloudflare pause only counts while its watch runs, i.e. it began from watching or queueing.
        """
        if not self.page or self.page.is_closed():
            return False
        url = urlparse(self.page.url)
        if url.netloc != 'on-line.1kuji.com' or url.path != DETAIL_PATH:
            return False
        if self.cloudflare_paused:
            return bool(self.cloudflare_task and not self.cloudflare_task.done())
        return self.phase in {'idle', 'waiting'}
