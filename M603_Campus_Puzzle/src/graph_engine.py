# graph_engine.py

from collections import defaultdict


class GraphScheduler:

    def __init__(self, classes, student_groups, timeslots):

        self.classes = classes
        self.student_groups = student_groups
        self.timeslots = timeslots

        self.graph = defaultdict(set)

        self.class_lookup = {
            cls["id"]: cls
            for cls in classes
        }

    # --------------------------------------------------
    # BUILD CONFLICT GRAPH
    # --------------------------------------------------

    def build_graph(self):

        class_ids = [
            cls["id"]
            for cls in self.classes
        ]

        # initialize nodes
        for class_id in class_ids:
            self.graph[class_id]

        # professor conflicts

        for i in range(len(self.classes)):

            for j in range(i + 1, len(self.classes)):

                c1 = self.classes[i]
                c2 = self.classes[j]

                if c1["professor"] == c2["professor"]:

                    self.graph[c1["id"]].add(c2["id"])
                    self.graph[c2["id"]].add(c1["id"])

        # student group conflicts

        for group, group_classes in self.student_groups.items():

            for i in range(len(group_classes)):

                for j in range(i + 1,
                               len(group_classes)):

                    c1 = group_classes[i]
                    c2 = group_classes[j]

                    self.graph[c1].add(c2)
                    self.graph[c2].add(c1)

        return self.graph

    # --------------------------------------------------
    # DISPLAY GRAPH
    # --------------------------------------------------

    def print_graph(self):

        print("\n===== CONFLICT GRAPH =====\n")

        for node in self.graph:

            print(
                f"{node} -> "
                f"{sorted(self.graph[node])}"
            )

    # --------------------------------------------------
    # WELSH POWELL COLORING
    # --------------------------------------------------

    def welsh_powell(self):

        colors = {}

        nodes = sorted(
            self.graph.keys(),
            key=lambda node: len(self.graph[node]),
            reverse=True
        )

        current_color = 0

        for node in nodes:

            if node in colors:
                continue

            colors[node] = current_color

            for other in nodes:

                if other in colors:
                    continue

                conflict = False

                for neighbor in self.graph[other]:

                    if (
                        neighbor in colors
                        and colors[neighbor]
                        == current_color
                    ):
                        conflict = True
                        break

                if not conflict:
                    colors[other] = current_color

            current_color += 1

        return colors

    # --------------------------------------------------
    # COLOR -> TIMESLOT
    # --------------------------------------------------

    def assign_timeslots(self):

        colors = self.welsh_powell()

        schedule = {}

        for class_id, color in colors.items():

            cls_info = self.class_lookup[class_id]

            if color < len(self.timeslots):

                schedule[class_id] = {
                    "timeslot":
                    self.timeslots[color],
                    "color":
                    color,
                    "room":
                    None,
                    "capacity":
                    None,
                    "students":
                    cls_info["students"],
                    "professor":
                    cls_info["professor"],
                    "waste":
                    0
                }

            else:

                schedule[class_id] = {
                    "timeslot":
                    "UNASSIGNED",
                    "color":
                    color,
                    "room":
                    None,
                    "capacity":
                    None,
                    "students":
                    cls_info["students"],
                    "professor":
                    cls_info["professor"],
                    "waste":
                    0
                }

        return schedule

    # --------------------------------------------------
    # PRINT RESULT
    # --------------------------------------------------

    def print_timeslot_schedule(self,
                                schedule):

        print(
            "\n===== GRAPH COLORING "
            "TIMESLOT ASSIGNMENT =====\n"
        )

        for class_id, info in schedule.items():

            print(
                f"{class_id:<10}"
                f"Timeslot: "
                f"{info['timeslot']}"
                f" (Color {info['color']})"
            )

    # --------------------------------------------------
    # CONFLICT CHECK
    # --------------------------------------------------

    def verify_schedule(self, schedule):

        conflicts = []

        for node in self.graph:

            for neighbor in self.graph[node]:

                if (
                    schedule[node]["timeslot"]
                    ==
                    schedule[neighbor]["timeslot"]
                ):
                    conflicts.append(
                        (node, neighbor)
                    )

        return conflicts