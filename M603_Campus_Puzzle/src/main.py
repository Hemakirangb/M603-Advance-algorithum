# main.py

import os

from utils import (
    create_directories,
    load_json,
    save_schedule_csv,
    save_conflict_report,
    save_summary_report,
    print_schedule,
    print_unscheduled,
    print_summary
)

from greedy_solver import GreedyScheduler
from graph_engine import GraphScheduler
from optimizer import RoomOptimizer
from backtracker import BacktrackingScheduler


def main():

    print("\n=====================================")
    print(" CAMPUS PUZZLE SCHEDULING SYSTEM ")
    print("=====================================\n")

    # =========================================
    # SETUP PATHS
    # =========================================

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_path = os.path.join(project_root, "data", "constraints.json")

    # =========================================
    # CREATE OUTPUT DIRECTORIES
    # =========================================

    create_directories(project_root)

    # =========================================
    # LOAD DATA
    # =========================================

    data = load_json(data_path)

    classes = data["classes"]
    rooms = data["rooms"]
    student_groups = data["student_groups"]
    timeslots = data["timeslots"]

    print("Data loaded successfully.")

    # =========================================
    # STAGE 1 : GREEDY BASELINE
    # =========================================

    print("\n=====================================")
    print(" STAGE 1 : GREEDY BASELINE ")
    print("=====================================\n")

    greedy = GreedyScheduler(
        classes,
        rooms,
        student_groups,
        timeslots
    )

    greedy_schedule = (
        greedy.create_schedule()
    )

    greedy.print_results()

    # =========================================
    # STAGE 2 : GRAPH COLORING
    # =========================================

    print("\n=====================================")
    print(" STAGE 2 : GRAPH COLORING ")
    print("=====================================\n")

    graph_scheduler = GraphScheduler(
        classes,
        student_groups,
        timeslots
    )

    graph_scheduler.build_graph()

    graph_scheduler.print_graph()

    graph_schedule = (
        graph_scheduler.assign_timeslots()
    )

    graph_scheduler.print_timeslot_schedule(
        graph_schedule
    )

    conflicts = (
        graph_scheduler.verify_schedule(
            graph_schedule
        )
    )

    print("\nConflict Check:")

    if conflicts:

        for conflict in conflicts:
            print(conflict)

    else:

        print(
            "No conflicts detected."
        )

    # =========================================
    # STAGE 3 : DYNAMIC PROGRAMMING
    # =========================================

    print("\n=====================================")
    print(" STAGE 3 : ROOM OPTIMIZATION ")
    print("=====================================\n")

    optimizer = RoomOptimizer(
        classes,
        rooms,
        graph_schedule
    )

    dp_schedule, total_waste, dp_unscheduled = (
        optimizer.optimize()
    )

    optimizer.print_schedule(
        dp_schedule,
        total_waste
    )

    optimizer.print_unscheduled(
        dp_unscheduled
    )

    # =========================================
    # STAGE 4 : BACKTRACKING
    # =========================================

    print("\n=====================================")
    print(" STAGE 4 : BACKTRACKING ")
    print("=====================================\n")

    # Use DP result as final result
    final_schedule = dp_schedule
    unscheduled = dp_unscheduled

    if len(dp_unscheduled) > 0:

        print(
            "Unscheduled classes found."
        )

        print(
            "Running Backtracking..."
        )

        backtracker = BacktrackingScheduler(
            classes,
            rooms,
            student_groups,
            timeslots
        )

        final_schedule, unscheduled = (
            backtracker.solve()
        )

        backtracker.print_schedule(
            final_schedule
        )

        backtracker.print_conflict_report(
            unscheduled
        )

    else:

        print(
            "No unscheduled classes."
        )

        print(
            "Backtracking not required."
        )

    # =========================================
    # SAVE OUTPUT FILES
    # =========================================

    print("\n=====================================")
    print(" SAVING OUTPUT FILES ")
    print("=====================================\n")

    save_schedule_csv(
        final_schedule,
        project_root
    )

    save_conflict_report(
        unscheduled,
        project_root
    )

    save_summary_report(
        final_schedule,
        unscheduled,
        project_root
    )

    # =========================================
    # FINAL REPORT
    # =========================================

    print_schedule(
        final_schedule
    )

    print_unscheduled(
        unscheduled
    )

    print_summary(
        final_schedule,
        unscheduled
    )

    print("\n=====================================")
    print(" PROCESS COMPLETED SUCCESSFULLY ")
    print("=====================================\n")


if __name__ == "__main__":
    main()