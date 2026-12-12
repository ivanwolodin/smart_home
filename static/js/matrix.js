(() => {
    const ROWS = 8;
    const COLS = 16;

    /*
     * Значения цветов:
     * 0 — выключен
     * 1 — красный
     * 2 — зелёный
     * 3 — синий
     */

    const COLORS = {
        1: '#ff453a',
        2: '#30d158',
        3: '#0a84ff'
    };

    const COLOR_NAMES = {
        0: 'выключен',
        1: 'красный',
        2: 'зелёный',
        3: 'синий'
    };

    const initialMatrix = window.INITIAL_MATRIX || [];

    const matrix = Array.from({ length: ROWS }, (_, row) =>

        Array.from({ length: COLS }, (_, col) => {

            const value = Number(initialMatrix[row]?.[col] ?? 0);

            return Number.isInteger(value) && value >= 0 && value <= 3
                ? value
                : 0;
        })
    );

    let currentColor = 1;
    let isDrawing = false;
    let lastCell = null;

    const grid = document.getElementById('matrixGrid');
    const palette = document.getElementById('matrixPalette');
    const clearButton = document.getElementById('matrixClear');
    const status = document.getElementById('matrixStatus');

    if (!grid || !palette || !clearButton || !status) {
        return;
    }

    /* Создание 128 светодиодов */

    for (let row = 0; row < ROWS; row++) {
        for (let col = 0; col < COLS; col++) {
            const led = document.createElement('button');

            led.type = 'button';
            led.className = 'matrix-led';

            led.dataset.row = row;
            led.dataset.col = col;
            led.dataset.color = 0;
            const value = matrix[row][col];

            led.dataset.color = value;

            if (value !== 0) {
                led.classList.add('is-on');

                led.style.setProperty(
                    '--led-color',
                    COLORS[value]
                );
            }
            led.setAttribute(
                'aria-label',
                `Ряд ${row + 1}, столбец ${col + 1}: ${COLOR_NAMES[value]}`
            );

            grid.appendChild(led);
        }
    }

    /* Возвращает копию состояния матрицы */

    function getMatrixData() {
        return matrix.map(row => [...row]);
    }

    /* Обновление счётчика включённых светодиодов */

    function updateStatus() {
        const count = matrix
            .flat()
            .filter(value => value !== 0)
            .length;

        status.textContent =
            `Включено ${count} из ${ROWS * COLS}`;
    }

    /* Уведомление об изменении матрицы */

    function notifyChange() {
        window.dispatchEvent(
            new CustomEvent('ledmatrix:change', {
                detail: {
                    matrix: getMatrixData()
                }
            })
        );
    }

    /* Зажечь или выключить один светодиод */

    function paintCell(led) {
        const row = Number(led.dataset.row);
        const col = Number(led.dataset.col);

        const key = `${row}-${col}`;

        if (lastCell === key) {
            return;
        }

        lastCell = key;

        matrix[row][col] = currentColor;

        led.dataset.color = currentColor;

        const isOn = currentColor !== 0;

        led.classList.toggle('is-on', isOn);

        if (isOn) {
            led.style.setProperty(
                '--led-color',
                COLORS[currentColor]
            );
        } else {
            led.style.removeProperty('--led-color');
        }

        led.setAttribute(
            'aria-label',
            `Ряд ${row + 1}, столбец ${col + 1}: ${COLOR_NAMES[currentColor]}`
        );

        updateStatus();
        notifyChange();
    }

    /* Выбор цвета */

    palette.addEventListener('click', event => {
        const button = event.target.closest('[data-matrix-color]');

        if (!button) {
            return;
        }

        currentColor = Number(button.dataset.matrixColor);

        palette.querySelectorAll('.matrix-color').forEach(item => {
            const selected = item === button;

            item.classList.toggle('active', selected);
            item.setAttribute('aria-pressed', String(selected));
        });
    });

    /* Начало рисования */

    grid.addEventListener('pointerdown', event => {
        const led = event.target.closest('.matrix-led');

        if (!led) {
            return;
        }

        if (event.pointerType === 'mouse' && event.button !== 0) {
            return;
        }

        event.preventDefault();

        isDrawing = true;
        lastCell = null;

        paintCell(led);
    });

    /* Рисование при перемещении указателя */

    document.addEventListener('pointermove', event => {
        if (!isDrawing) {
            return;
        }

        const target = document.elementFromPoint(
            event.clientX,
            event.clientY
        );

        const led = target instanceof Element
            ? target.closest('#matrixGrid .matrix-led')
            : null;

        if (led) {
            paintCell(led);
        }
    });

    /* Завершение рисования */

    function stopDrawing() {
        isDrawing = false;
        lastCell = null;
    }

    document.addEventListener('pointerup', stopDrawing);
    document.addEventListener('pointercancel', stopDrawing);
    window.addEventListener('blur', stopDrawing);

    grid.addEventListener('contextmenu', event => {
        event.preventDefault();
    });

    /* Полная очистка матрицы */

    clearButton.addEventListener('click', () => {
        for (let row = 0; row < ROWS; row++) {
            for (let col = 0; col < COLS; col++) {
                matrix[row][col] = 0;
            }
        }

        grid.querySelectorAll('.matrix-led').forEach(led => {
            led.dataset.color = 0;
            led.classList.remove('is-on');
            led.style.removeProperty('--led-color');
        });

        updateStatus();
        notifyChange();
    });

    /* Публичная функция для получения состояния матрицы */

    window.getLedMatrixData = getMatrixData;

    updateStatus();
})();

// ===== ОТПРАВКА МАТРИЦЫ ЧЕРЕЗ FLASK =====

let matrixSendTimer = null;

window.addEventListener('ledmatrix:change', event => {

    // Преобразуем двумерный массив 8x16 в строку из 128 символов
    const pixels = event.detail.matrix.flat().join('');

    // Небольшая задержка, чтобы не отправлять MQTT при каждом движении мыши
    clearTimeout(matrixSendTimer);

    matrixSendTimer = setTimeout(async () => {

        try {

            const response = await fetch('/api/matrix', {
                method: 'POST',

                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify({
                    pixels: pixels
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error: ${response.status}`);
            }

            console.log('Матрица отправлена:', pixels);

        } catch (error) {
            console.error('Ошибка отправки матрицы:', error);
        }

    }, 120);

});