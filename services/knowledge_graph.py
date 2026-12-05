from pyvis.network import Network


def build_graph(entities, compliance):

    net = Network(
        height="700px",
        width="100%",
        bgcolor="white",
        font_color="black"
    )

    net.barnes_hut()

    # Main Node
    net.add_node(
        "Plant",
        label="🏭 Plant",
        color="green",
        size=35
    )

    # Equipment Nodes

    for entity in entities:

        if entity[0] == "Equipment":

            net.add_node(
                entity[1],
                label=entity[1],
                color="orange",
                size=25
            )

            net.add_edge(
                "Plant",
                entity[1]
            )

    # Compliance Nodes

    for item in compliance:

        issue = item[0]

        severity = item[1]

        color = "green"

        if severity == "High":
            color = "red"

        elif severity == "Medium":
            color = "yellow"

        net.add_node(
            issue,
            label=issue,
            color=color,
            size=18
        )

        for entity in entities:

            if entity[0] == "Equipment":

                net.add_edge(
                    entity[1],
                    issue
                )

    net.save_graph("templates/graph.html")