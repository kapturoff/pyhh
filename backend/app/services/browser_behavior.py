"""
Утилита для имитации человекоподобного поведения в браузере через Playwright.

Все три публичных метода добавляют случайные задержки и слегка рандомизируют
координаты, чтобы трафик выглядел менее роботизированным.
"""

from random import randint, random

from playwright.async_api import Locator, Page

# Вероятность того, что случайное действие вообще произойдёт.
# При значении 0.75 действие выполняется в ~75 % случаев.
_GENERAL_CHANCE: float = 0.75

# Диапазон задержки клика в мс (между mousedown и mouseup).
_CLICK_DELAY_MS: tuple[int, int] = (20, 200)

# Диапазон одного шага прокрутки в пикселях.
_SCROLL_STEP_PX: tuple[int, int] = (400, 1000)

# Диапазоны случайных пауз между действиями, мс.
_WAIT_MS: dict[str, tuple[int, int]] = {
    "action": (1000, 6500),
    "scroll": (300, 1200),
    "mouse_move": (500, 1500),
}


def _normalize(locator: str | Locator, page: Page) -> Locator:
    return page.locator(locator) if isinstance(locator, str) else locator


class HumanBehavior:
    """Имитирует человекоподобное поведение пользователя в браузере."""

    async def simulate_random_mouse_movement(self, page: Page) -> None:
        """
        С вероятностью _GENERAL_CHANCE перемещает курсор в 1–3 случайные точки
        внутри viewport, имитируя чтение страницы.

        Если «не повезло» — просто возвращает управление без каких-либо действий.
        """
        if random() > _GENERAL_CHANCE:
            return

        points = randint(1, 3)
        viewport_w: int = await page.evaluate("window.innerWidth") or 1000
        viewport_h: int = await page.evaluate("window.innerHeight") or 1000

        for _ in range(points):
            x = randint(0, viewport_w)
            y = randint(0, viewport_h)

            await page.mouse.move(x, y, steps=10)
            await self.random_wait(page, "mouse_move")

    async def click_on_element(self, page: Page, locator: str | Locator) -> None:
        """
        Двигает курсор к центру элемента (с лёгким случайным смещением),
        а затем выполняет клик с рандомизированной задержкой между
        нажатием и отпусканием кнопки мыши.

        Принимает строковый CSS/text-селектор или готовый Playwright `Locator`.
        Выбрасывает `ValueError`, если у элемента нет bounding box
        (не прикреплён к DOM или скрыт).
        """
        element = _normalize(locator, page)

        await element.scroll_into_view_if_needed()

        bbox = await element.bounding_box()

        if bbox is None:
            raise ValueError(f"Элемент не найден или скрыт: {locator!r}")

        x = bbox["x"] + bbox["width"] / 2 + randint(-5, 5)
        y = bbox["y"] + bbox["height"] / 2 + randint(-5, 5)

        await page.mouse.move(x, y, steps=randint(5, 15))
        await page.mouse.click(x, y, delay=randint(*_CLICK_DELAY_MS))

    async def scroll_until_found(
        self,
        page: Page,
        locator: str,
        index: int,
    ) -> Locator | None:
        """
        Прокручивает страницу вниз, пока элемент с заданным ``index`` не появится в DOM,
        или пока не достигнут конец страницы.

        Возвращает ``Locator`` на найденный элемент или ``None`` если дошли до конца.
        Используется для постепенного обхода списка вакансий без предварительной
        загрузки всего DOM.
        """

        while True:
            count = await page.locator(locator).count()

            if count > index:
                return page.locator(locator).nth(index)

            # Пробуем прокрутить — вдруг подгрузятся новые элементы.
            prev_scroll_y: float = await page.evaluate("window.scrollY") or 0

            await page.mouse.wheel(0, randint(*_SCROLL_STEP_PX))
            await self.random_wait(page, "scroll")

            scroll_y: float = await page.evaluate("window.scrollY") or 0

            if scroll_y == prev_scroll_y:
                # Страница не прокрутилась — мы на самом дне.
                return None

    async def scroll_to_the_bottom(self, page: Page, locator: str | Locator) -> None:
        """
        Прокручивает страницу вниз до тех пор, пока нижняя граница элемента
        не окажется в пределах viewport.

        Алгоритм:
        1. Получает абсолютную координату нижней границы элемента в документе
           через `getBoundingClientRect` + `window.scrollY`.
        2. В цикле выполняет случайные шаги прокрутки колесом мыши,
           пока `scrollY + innerHeight < target_y`.
        3. Если страница больше не прокручивается (scrollY не изменился), выходит.

        Принимает строковый CSS/text-селектор или готовый Playwright `Locator`.
        """
        element = _normalize(locator, page)

        target_y: float = await element.evaluate(
            "el => el.getBoundingClientRect().bottom + window.scrollY"
        )

        while True:
            scroll_y: float = await page.evaluate("window.scrollY") or 0
            viewport_h: float = await page.evaluate("window.innerHeight") or 1000

            if scroll_y + viewport_h >= target_y:
                break

            prev_scroll_y = scroll_y

            await page.mouse.wheel(randint(0, 3), randint(*_SCROLL_STEP_PX))
            await self.random_wait(page, "scroll")

            scroll_y = await page.evaluate("window.scrollY") or 0

            if scroll_y == prev_scroll_y:
                break

    async def random_wait(
        self,
        page: Page,
        kind: str = "action",
        wait_for_sure: bool = False,
    ) -> None:
        """
        Ждёт случайное время из диапазона, соответствующего типу `kind`.

        Если `wait_for_sure=False`, то с вероятностью (1 − _GENERAL_CHANCE)
        функция не ждёт вообще ничего.

        `kind` принимает значения ``"action"`` (долгая пауза), ``"scroll"``
        (короткая) и ``"mouse_move"`` (средняя).
        """
        if not wait_for_sure and random() > _GENERAL_CHANCE:
            return

        ms_range = _WAIT_MS.get(kind, _WAIT_MS["action"])

        await page.wait_for_timeout(randint(*ms_range))


behavior = HumanBehavior()
