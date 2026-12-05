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

new Chart(document.getElementById("severityChart"),{

type:"doughnut",

data:{

labels: {{ severity_labels|tojson }},

datasets:[{

data: {{ severity_values|tojson }},

backgroundColor:[

"#dc3545",

"#ffc107",

"#28a745"

]

}]

}

});

