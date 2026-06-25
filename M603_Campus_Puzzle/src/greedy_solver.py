# greedy_solver.py

from collections import defaultdict


class GreedyScheduler:

    def __init__(self, classes, rooms, student_groups, timeslots):

        self.classes = sorted(
            classes,
            key=lambda x: x["students"],
            reverse=True
        )

        self.rooms = rooms
        self.student_groups = student_groups
        self.timeslots = timeslots

        self.schedule = {}
        self.unscheduled = []

    def get_groups_for_class(self, class_id):

        groups = []

        for group, class_list in self.student_groups.items():
            if class_id in class_list:
                groups.append(group)

        return groups

    def has_professor_conflict(self, cls, timeslot):

        for scheduled_class, info in self.schedule.items():

            if info["timeslot"] != timeslot:
                continue

            if info["professor"] == cls["professor"]:
                return True

        return False

    def has_student_group_conflict(self, cls, timeslot):

        current_groups = self.get_groups_for_class(cls["id"])

        for scheduled_class, info in self.schedule.items():

            if info["timeslot"] != timeslot:
                continue

            scheduled_groups = self.get_groups_for_class(
                scheduled_class
            )

            if set(current_groups).intersection(
                    set(scheduled_groups)):
                return True

        return False

    def is_room_available(self, room_id, timeslot):

        for _, info in self.schedule.items():

            if (
                info["room"] == room_id
                and info["timeslot"] == timeslot
            ):
                return False

        return True

    def create_schedule(self):

        for cls in self.classes:

            assigned = False

            for timeslot in self.timeslots:

                if self.has_professor_conflict(
                        cls, timeslot):
                    continue

                if self.has_student_group_conflict(
                        cls, timeslot):
                    continue

                for room in self.rooms:

                    if room["capacity"] < cls["students"]:
                        continue

                    if not self.is_room_available(
                            room["id"], timeslot):
                        continue

                    waste = (
                        room["capacity"]
                        - cls["students"]
                    )

                    self.schedule[cls["id"]] = {
                        "timeslot": timeslot,
                        "room": room["id"],
                        "students": cls["students"],
                        "capacity": room["capacity"],
                        "waste": waste,
                        "professor": cls["professor"]
                    }

                    assigned = True
                    break

                if assigned:
                    break

            if not assigned:

                self.unscheduled.append({
                    "class": cls["id"],
                    "reason":
                    "No feasible room/timeslot"
                })

        return self.schedule

    def print_results(self):

        print("\n===== GREEDY SCHEDULE =====\n")

        for class_id, info in self.schedule.items():

            print(
                f"Scheduled "
                f"{class_id} "
                f"{info['timeslot']} "
                f"{info['room']} "
                f"Wasted {info['waste']} seats"
            )

        print("\n===== UNSCHEDULED =====\n")

        if not self.unscheduled:
            print("All classes scheduled.")

        for item in self.unscheduled:

            print(
                f"Unscheduled "
                f"{item['class']} "
                f"- "
                f"{item['reason']}"
            )

    def get_conflict_report(self):

        return self.unscheduled