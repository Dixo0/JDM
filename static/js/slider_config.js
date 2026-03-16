document.addEventListener('DOMContentLoaded', function () {
    const slider = document.getElementById('slider-range');
    if (!slider) return;

    // Скрытые инпуты для Django
    const pMinInput = document.getElementById('p_min_input');
    const pMaxInput = document.getElementById('p_max_input');
    
    // Текстовые поля для отображения
    const pMinDisplay = document.getElementById('price-min-val');
    const pMaxDisplay = document.getElementById('price-max-val');

    // Тянем стартовые значения из HTML
    const startMin = parseInt(slider.dataset.startMin) || 0;
    const startMax = parseInt(slider.dataset.startMax) || 10000000;

    noUiSlider.create(slider, {
        start: [startMin, startMax],
        connect: true,
        range: {
            'min': 0,
            'max': 10000000
        },
        step: 1000
    });

    slider.noUiSlider.on('update', function (values, handle) {
        const val0 = Math.round(values[0]);
        const val1 = Math.round(values[1]);
        
        pMinDisplay.innerHTML = "$" + (val0 / 1000) + "k";
        pMaxDisplay.innerHTML = "$" + (val1 / 1000) + "k";
        
        pMinInput.value = val0;
        pMaxInput.value = val1;
    });
});

slider.noUiSlider.on('change', function () {
    // Находим ближайшую форму и отправляем её
    slider.closest('form').submit();
});