# optimizer.py

from collections import defaultdict


class RoomOptimizer:

    def __init__(self,
                 classes,
                 rooms,
                 graph_schedule):

        self.classes = classes
        self.rooms = rooms
        self.graph_schedule = graph_schedule

        self.class_lookup = {
            c["id"]: c
            for c in classes
        }

    # --------------------------------------------------
    # GROUP CLASSES BY TIMESLOT
    # --------------------------------------------------

    def group_by_timeslot(self):

        slots = defaultdict(list)

        for class_id, info in self.graph_schedule.items():

            timeslot = info.get("timeslot", "UNASSIGNED")

            if timeslot == "UNASSIGNED":
                continue

            slots[timeslot].append(class_id)

        return slots

    # --------------------------------------------------
    # DP ROOM ASSIGNMENT
    # --------------------------------------------------

    def optimize_timeslot(self,
                          class_ids):

        class_ids = sorted(
            class_ids,
            key=lambda cid:
            self.class_lookup[cid]["students"],
            reverse=True
        )

        available_rooms = sorted(
            self.rooms,
            key=lambda r: r["capacity"]
        )

        n = len(class_ids)
        m = len(available_rooms)

        memo = {}

        def dp(class_index, used_mask):

            if class_index == n:
                return 0, []

            state = (class_index, used_mask)

            if state in memo:
                return memo[state]

            class_id = class_ids[class_index]

            students = (
                self.class_lookup[class_id]
                ["students"]
            )

            best_cost = float("inf")
            best_assignment = []

            for room_index in range(m):

                if used_mask & (1 << room_index):
                    continue

                room = available_rooms[room_index]

                if room["capacity"] < students:
                    continue

                waste = (
                    room["capacity"]
                    - students
                )

                future_cost, future_assignments = dp(
                    class_index + 1,
                    used_mask | (1 << room_index)
                )

                total_cost = waste + future_cost

                if total_cost < best_cost:

                    best_cost = total_cost

                    best_assignment = [
                        (
                            class_id,
                            room["id"],
                            room["capacity"],
                            waste
                        )
                    ] + future_assignments

            memo[state] = (
                best_cost,
                best_assignment
            )

            return memo[state]

        return dp(0, 0)

    # --------------------------------------------------
    # OPTIMIZE ALL TIMESLOTS
    # --------------------------------------------------

    def optimize(self):

        grouped = self.group_by_timeslot()

        final_schedule = {}

        total_waste = 0

        unscheduled = []

        for timeslot, class_ids in grouped.items():

            cost, assignments = (
                self.optimize_timeslot(
                    class_ids
                )
            )

            total_waste += cost

            assigned_classes = set()

            for (
                class_id,
                room_id,
                capacity,
                waste
            ) in assignments:

                assigned_classes.add(class_id)

                final_schedule[class_id] = {

                    "timeslot":
                    timeslot,

                    "room":
                    room_id,

                    "capacity":
                    capacity,

                    "students":
                    self.class_lookup[class_id]
                    ["students"],

                    "waste":
                    waste
                }

            for class_id in class_ids:

                if class_id not in assigned_classes:

                    unscheduled.append(
                        {
                            "class":
                            class_id,

                            "reason":
                            "No feasible room"
                        }
                    )

        return (
            final_schedule,
            total_waste,
            unscheduled
        )

    # --------------------------------------------------
    # PRINT RESULTS
    # --------------------------------------------------

    def print_schedule(self,
                       schedule,
                       total_waste):

        print(
            "\n===== DYNAMIC PROGRAMMING "
            "ROOM OPTIMIZATION =====\n"
        )

        for class_id, info in schedule.items():

            print(

                f"{class_id:<10}"

                f"{info['timeslot']:<8}"

                f"{info['room']:<8}"

                f"Students={info['students']:<4}"

                f"Capacity={info['capacity']:<4}"

                f"Waste={info['waste']}"
            )

        print(
            f"\nTOTAL WASTED SEATS: "
            f"{total_waste}"
        )

    # --------------------------------------------------
    # CONFLICT REPORT
    # --------------------------------------------------

    def print_unscheduled(
            self,
            unscheduled):

        print(
            "\n===== UNSCHEDULED "
            "CLASSES =====\n"
        )

        if not unscheduled:
            print(
                "All classes successfully "
                "assigned to rooms."
            )
            return

        for item in unscheduled:

            print(
                f"{item['class']} -> "
                f"{item['reason']}"
            )