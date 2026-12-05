from pyvis.network import Network


def generate_graph(entities, compliance):

    net = Network(
        height="700px",
        width="100%",
        bgcolor="#ffffff",
        font_color="black"
    )

    net.barnes_hut()

    added = set()

    # Equipment

    for entity in entities:

        entity_type = entity[0]
        entity_name = entity[1]

        if entity_name not in added:

            if entity_type == "Equipment":

                color = "#4CAF50"

            elif entity_type == "Standard":

                color = "#2196F3"

            else:

                color = "#FFC107"

            net.add_node(
                entity_name,
                label=entity_name,
                color=color,
                title=entity_type
            )

            added.add(entity_name)

    # Compliance

    for issue in compliance:

        issue_name = issue[0]

        if issue_name not in added:

            net.add_node(

                issue_name,

                color="#F44336",

                title="Compliance Issue"

            )

            added.add(issue_name)

    # Connections

    equipments = [

        e[1]

        for e in entities

        if e[0] == "Equipment"

    ]

    for equipment in equipments:

        for issue in compliance:

            net.add_edge(

                equipment,

                issue[0],

                color="red"

            )

    net.show("templates/graph.html", notebook=False)