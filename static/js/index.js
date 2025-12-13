// static/index.js

const slider = document.getElementById('brightnessSlider');
const valueSpan = document.getElementById('brightnessValue');
const lightIcon = document.getElementById('lightIcon');
const toggleButton = document.getElementById('toggleButton');


let debounceTimer;

// Обновление иконки и текста
function updateUI(dutyCycle) {
    valueSpan.textContent = dutyCycle;
    // Обновляем CSS-переменную для управления цветом и тенью иконки
    lightIcon.style.setProperty('--brightness', dutyCycle + '%'); 
    
    // Обновление кнопки
    if (dutyCycle > 0) {
        toggleButton.textContent = "Выключить Свет";
        toggleButton.classList.remove('off');
    } else {
        toggleButton.textContent = "Включить Свет";
        toggleButton.classList.add('off');
    }
}

function sendBrightness(dutyCycle) {
    fetch('/set_brightness', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ duty_cycle: dutyCycle })
    })
    .then(async response => {
        if (!response.ok) {
            let errorText;
            try {
                const data = await response.json();
                errorText = data.message || JSON.stringify(data);
            } catch {
                errorText = await response.text();
            }
            throw new Error(`HTTP ошибка ${response.status}: ${errorText}`);
        }
        return response.json();
    })
    .then(data => {
        if (data.status === 'success') {
            console.log('Яркость успешно установлена:', data.brightness);
        } else {
            alert('Ошибка сервера: ' + (data.message || 'Неизвестная ошибка'));
        }
    })
    .catch(error => {
        console.error('Ошибка сети или сервера:', error);
        // Оставьте или удалите alert, если он мешает
        alert('Не удалось связаться с сервером: ' + error.message); 
    });
}


// Обработчик ползунка (с дебаунсом для оптимизации)
slider.oninput = function() {
    const dutyCycle = parseInt(this.value);
    updateUI(dutyCycle);

    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
        sendBrightness(dutyCycle);
    }, 100); 
}

// Обработчик для кнопки Вкл/Выкл
toggleButton.onclick = function() {
    const currentDutyCycle = parseInt(slider.value);
    let newDutyCycle;

    if (currentDutyCycle > 0) {
        // Выключить (установить на 0)
        newDutyCycle = 0;
    } else {
        // Включить. Установим на 80% или на предыдущее сохраненное значение
        newDutyCycle = 80; 
    }
    
    slider.value = newDutyCycle;
    updateUI(newDutyCycle);
    sendBrightness(newDutyCycle);
}



const tabButtons = document.querySelectorAll('.tab-button');
const tabContents = document.querySelectorAll('.tab-content');

function switchTab(tabId) {
    // Деактивировать все кнопки и скрыть все содержимое
    tabButtons.forEach(button => button.classList.remove('active'));
    tabContents.forEach(content => content.classList.remove('active'));

    // Активировать выбранную кнопку и показать содержимое
    document.querySelector(`.tab-button[data-tab="${tabId}"]`).classList.add('active');
    document.getElementById(tabId).classList.add('active');
}

// Добавить обработчики кликов на кнопки вкладок
tabButtons.forEach(button => {
    button.addEventListener('click', () => {
        const tabId = button.getAttribute('data-tab');
        switchTab(tabId);
    });
});


// Инициализация UI при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    // Инициализация яркости
    if (slider) {
        const initialValue = parseInt(slider.value); 
        updateUI(initialValue);
    }
    
    // Инициализация первой вкладки (на случай, если active класс не был добавлен в HTML)
    // switchTab('lighting'); // Можно включить, если нужно явно установить вкладку
});

window.addEventListener('pageshow', function(event) {
        // Проверяем, была ли страница восстановлена из BF Cache (замороженного состояния).
        if (event.persisted) {
            console.log('App restored from BF Cache. Forcing reload.');
            // Немедленная полная перезагрузка страницы
            window.location.reload(); 
            
            // ИЛИ: 
            // Вместо полной перезагрузки, можно вызвать вашу функцию 
            // обновления данных (например, updateMyFlaskData())
        }
    });