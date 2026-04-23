$(document).ready(function () {
    function fetchClimatData() {
    $.ajax({
        type: 'GET',
        url: '/connect/climat',
        dataType: 'json',
        contentType: 'application/json',
        success: function (data) {
            $('#climat_temperature').text(data.temperature);
            $('#climat_humidity').text(data.humidity);
            $('#heater_state').text(data.heater_on ? "Включен" : "Выключен");
            $('#humidifier_state').text(data.humidifier_on ? "Включен" : "Выключен");
        },
        error: function () {
            console.error("Ошибка при получении данных для климат-контроля.");
        }
    });
}

    function fetchFeedbackData() {
        $.ajax({
            type: 'GET',
            url: '/connect/feedback',
            dataType: 'json',
            contentType: 'application/json',
            success: function (data) {
                $('#feedback_very_good').text(data.feedback_summary["Очень хороших"]);
                $('#feedback_good').text(data.feedback_summary["Хороших"]);
                $('#feedback_normal').text(data.feedback_summary["Обычных"]);
                $('#feedback_bad').text(data.feedback_summary["Плохих"]);
                $('#feedback_very_bad').text(data.feedback_summary["Очень плохих"]);
            },
            error: function () {
                console.error("Ошибка при получении данных для отзывов.");
            }
        });
    }

    $('#send_command').click(function() {
        const command = $('#command_input').val();
        if (command) {
            $.ajax({
                type: 'POST',
                url: '/command',
                data: JSON.stringify({command: command}),
                dataType: 'json',
                contentType: 'application/json',
                success: function(response) {
                    $('#command_status').text(response.status).css('color', 'green');
                },
                error: function() {
                    $('#command_status').text('Ошибка отправки команды').css('color', 'red');
                }
            });
        }
    });

    function fetchLightData() {
       $.ajax({
           type: 'GET',
           url: '/connect/light',
           dataType: 'json',
           contentType: 'application/json',
           success: function(data) {
               $('#light_state').text(data.light_state ? "Включен" : "Выключен");
           },
           error: function() {
               console.error("Ошибка при получении данных об освещении.");
           }
       });
    }


    function fetchOrderData() {
        $.ajax({
            type: 'GET',
            url: '/connect/order',
            dataType: 'json',
            contentType: 'application/json',
            success: function (data) {
                let orderStatuses = '';
                data.orders.forEach(function (order) {
                    orderStatuses += `<li>Заказ #${order.order_id} - Статус: ${order.status}</li>`;
                });
                $('#order_statuses').html(orderStatuses);
            },
            error: function () {
                console.error("Ошибка при получении данных для заказов.");
            }
        });
    }

    setInterval(function () {
        fetchClimatData();
        fetchFeedbackData();
        fetchOrderData();
        fetchLightData();  // Добавлено
    }, 1000);
});
