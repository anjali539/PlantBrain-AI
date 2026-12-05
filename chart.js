new Chart(document.getElementById("equipmentChart"), {

    type: "bar",

    data: {

        labels: ["Pump", "Tank", "Valve"],

        datasets: [{
            label: "Equipment",
            data: [5, 2, 1],
            backgroundColor: [
                "#0d6efd",
                "#198754",
                "#ffc107"
            ],
            borderWidth: 1
        }]

    },

    options: {

        responsive: true,

        plugins: {

            legend: {

                display: true

            }

        }

    }

});
