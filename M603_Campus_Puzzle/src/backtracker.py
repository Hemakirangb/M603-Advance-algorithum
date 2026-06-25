# backtracker.py

class BacktrackingScheduler:

    def __init__(self,
                 classes,
                 rooms,
                 student_groups,
                 timeslots):

        self.classes = classes
        self.rooms = rooms
        self.student_groups = student_groups
        self.timeslots = timeslots

        self.class_lookup = {
            cls["id"]: cls
            for cls in classes
        }

        self.best_schedule = {}
        self.best_count = 0

    # -----------------------------------------
    # STUDENT GROUP LOOKUP
    # -----------------------------------------

    def get_groups(self, class_id):

        groups = []

        for group, class_list in self.student_groups.items():

            if class_id in class_list:
                groups.append(group)

        return groups

    # -----------------------------------------
    # ROOM CONFLICT
    # -----------------------------------------

    def room_conflict(self,
                      schedule,
                      room_id,
                      timeslot):

        for _, info in schedule.items():

            if (
                info["room"] == room_id
                and
                info["timeslot"] == timeslot
            ):
                return True

        return False

    # -----------------------------------------
    # PROFESSOR CONFLICT
    # -----------------------------------------

    def professor_conflict(self,
                           schedule,
                           class_id,
                           timeslot):

        professor = (
            self.class_lookup[class_id]
            ["professor"]
        )

        for scheduled_class, info in schedule.items():

            if info["timeslot"] != timeslot:
                continue

            scheduled_professor = (
                self.class_lookup[scheduled_class]
                ["professor"]
            )

            if professor == scheduled_professor:
                return True

        return False

    # -----------------------------------------
    # STUDENT GROUP CONFLICT
    # -----------------------------------------

    def group_conflict(self,
                       schedule,
                       class_id,
                       timeslot):

        current_groups = (
            self.get_groups(class_id)
        )

        for scheduled_class, info in schedule.items():

            if info["timeslot"] != timeslot:
                continue

            scheduled_groups = (
                self.get_groups(
                    scheduled_class
                )
            )

            if set(current_groups).intersection(
                    scheduled_groups):
                return True

        return False

    # -----------------------------------------
    # VALIDATION
    # -----------------------------------------

    def is_valid(self,
                 schedule,
                 class_id,
                 room,
                 timeslot):

        students = (
            self.class_lookup[class_id]
            ["students"]
        )

        # PRUNING 1
        if room["capacity"] < students:
            return False

        # PRUNING 2
        if self.room_conflict(
                schedule,
                room["id"],
                timeslot):
            return False

        # PRUNING 3
        if self.professor_conflict(
                schedule,
                class_id,
                timeslot):
            return False

        # PRUNING 4
        if self.group_conflict(
                schedule,
                class_id,
                timeslot):
            return False

        return True

    # -----------------------------------------
    # RECURSIVE BACKTRACKING
    # -----------------------------------------

    def backtrack(self,
                  class_ids,
                  index,
                  schedule):

        if len(schedule) > self.best_count:

            self.best_count = len(schedule)

            self.best_schedule = (
                schedule.copy()
            )

        if index == len(class_ids):
            return

        class_id = class_ids[index]

        for timeslot in self.timeslots:

            for room in self.rooms:

                if self.is_valid(
                        schedule,
                        class_id,
                        room,
                        timeslot):

                    waste = (
                        room["capacity"]
                        -
                        self.class_lookup[
                            class_id
                        ]["students"]
                    )

                    schedule[class_id] = {

                        "timeslot":
                        timeslot,

                        "room":
                        room["id"],

                        "capacity":
                        room["capacity"],

                        "students":
                        self.class_lookup[
                            class_id
                        ]["students"],

                        "waste":
                        waste
                    }

                    self.backtrack(
                        class_ids,
                        index + 1,
                        schedule
                    )

                    del schedule[class_id]

    # -----------------------------------------
    # RUN
    # -----------------------------------------

    def solve(self):

        sorted_classes = sorted(

            [c["id"] for c in self.classes],

            key=lambda cid:
            self.class_lookup[cid]
            ["students"],

            reverse=True
        )

        self.backtrack(
            sorted_classes,
            0,
            {}
        )

        scheduled = set(
            self.best_schedule.keys()
        )

        unscheduled = []

        for class_id in sorted_classes:

            if class_id not in scheduled:

                unscheduled.append({

                    "class":
                    class_id,

                    "reason":
                    "No feasible assignment"
                })

        return (
            self.best_schedule,
            unscheduled
        )

    # -----------------------------------------
    # PRINT SCHEDULE
    # -----------------------------------------

    def print_schedule(
            self,
            schedule):

        print(
            "\n===== BACKTRACKING "
            "BEST-EFFORT SCHEDULE =====\n"
        )

        for class_id, info in schedule.items():

            print(

                f"Scheduled "

                f"{class_id:<10}"

                f"{info['timeslot']:<8}"

                f"{info['room']:<8}"

                f"Wasted "
                f"{info['waste']} seats"
            )

    # -----------------------------------------
    # CONFLICT REPORT
    # -----------------------------------------

    def print_conflict_report(
            self,
            unscheduled):

        print(
            "\n===== CONFLICT REPORT =====\n"
        )

        if not unscheduled:

            print(
                "No unscheduled classes."
            )
            return

        for item in unscheduled:

            print(

                f"Unscheduled "

                f"{item['class']} "

                f"Reason: "

                f"{item['reason']}"
            )

    # -----------------------------------------
    # SAVE REPORT
    # -----------------------------------------

    def save_conflict_report(
            self,
            unscheduled,
            filename="../outputs/conflict_report.txt"):

        with open(
                filename,
                "w",
                encoding="utf-8") as file:

            file.write(
                "CONFLICT REPORT\n\n"
            )

            if not unscheduled:

                file.write(
                    "No unscheduled classes."
                )

            else:

                for item in unscheduled:

                    file.write(

                        f"Unscheduled "
                        f"{item['class']} "
                        f"- "
                        f"{item['reason']}\n"
                    )