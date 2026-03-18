import numpy as np
from dateutil import parser
from dateutil.parser import ParserError
from prettytable import PrettyTable
from prettytable import from_csv
from pathlib import Path
import itertools
import re
import math

# Use path cs bf said so
def show_last_period_info(filename: Path | None = None):

    if filename is None:
        filename = Path("period_dates.csv")

    # Read the file
    with filename.open() as file:
        lines = file.readlines()

    # Check if the last file has any logged periods in it
    if len(lines) < 2:
        print("\nYou haven`t logged any period dates yet.", end=2*"\n")
        return
    
    # Extract the last logged period's start, end, and cycle length
    split = lines[-1].strip().split(",")[:3]
    last_period_start_date, last_period_end_date, last_cycle_length = [element.strip() for element in split]
    print(lines[-1].strip().split(","))

    # Print info to user
    print(
        f"Your last period started on {last_period_start_date} and ended on {last_period_end_date}",
        f"Your last period lasted {last_cycle_length} days.", 
        sep="\n", 
        end=2*"\n"
    )

        


# Ask the user if they want to view or upload more period data.
def get_period_count() -> int:
    while True:
        # Prompt the user to enter yes or no
        answer = input("\nDo you want to get info/upload more dates? (yes/no) ").strip()

        # Check if the input matches yes or no (any capitalization)
        match = re.fullmatch(r"y(es)?|n(o)?", answer, re.IGNORECASE)
        if match:
            break
        else:
            print("\nPlease enter yes or no. ")

    answer = match.group()[0]
    if answer == "n":
        return 0
    
    # Ask the user how many periods they want to display
    while True:
        try:
            number_of_periods_to_output = int(input("\nEnter the number of periods to display: "))
        except Exception as e:
            print(f"\033[91mError while attempting int conversion: {e}.\033[97m")
            continue
        return number_of_periods_to_output


# def display_more_periods(number_of_periods_to_output):
#     with open(filename) as fp:
#         period_table = from_csv(fp)

        

def ask_for_new_period_entry():
    while True:
        try:
            # Ask the user for the start date
            start_text = input("\nEnter start date: \n_total_cycles")
            start_date = parser.parse(start_text, dayfirst=True)

            # Ask the user for the end date
            end_text = input("\nEnter end date: \n_total_cycles")
            end_date = parser.parse(end_text, dayfirst=True)
            
            # Check if the end date is after the start date
            if end_date > start_date:
                cycle_length = end_date - start_date
                return start_date, end_date, cycle_length.days   # valid period, exit function
            else:
                print("\nEnd date must come after the start date. Please try again.\n_total_cycles")
            
        except ParserError:
            # Catch invalid date input and ask again
            print("\nInvalid date format.Please try again.\n_total_cycles")


#  Append a new period entry to 'period_dates.txt'.
def insert_data(start_date, end_date, cycle_length):
     # Open file in append mode and write the data
     with open("peiod_dates.txt", "a") as f:
        f.write(f"{start_date}{end_date}{cycle_length}")
     
def weighted_avg_coefficient(file="period_dates.txt"):

    # Extract the column containing the cycle lengths
    cycle_durations = np.loadtxt("period_dates.txt", delimiter=",", usecols=2, skiprows=1)
    
    # The length of the cyles array
    n_total_cycles = len(cycle_durations)

    # Filter the number of values we want to consider
    MAX_CYCLE_COUNT = 10

    n_recent_cycles = np.clip(n_total_cycles, None, MAX_CYCLE_COUNT)
    cycles_to_be_used = cycle_durations[-n_recent_cycles:]
    
    # Calculate the mean value of the recent cycles
    recent_average = np.mean(cycles_to_be_used)
    
    # Calculate the std of the recent cycles (Bessel corrected since the recent values are calculated based on the data)
    recent_std = np.std(cycles_to_be_used, ddof=1)


    # Compute the recency weights
    # The decay constant (rec values = 0.2 - 0.4)
    DECAY_CONSTANT = 0.3
    f_recent = [np.exp(-DECAY_CONSTANT*(n_total_cycles-cycle)) for cycle in range(n_total_cycles)]

    # Compute the data-driven weights
    f_data = []
    for cycle_duration in cycle_durations:
        f_data.append(1 / (1 + (abs(cycle_duration - recent_average)) / recent_std))

    # Normalize the total weights
    weight = (f_recent * f_data) / np.linalg.norm(f_recent * f_data)
    print(f"{weight=}")

    # Compute predicted cycle length
    cycle_length = np.sum(weight * cycle_durations)

    # Compute predicted cycle std
    cycle_length_variance = np.sum(weight * (cycle_durations - cycle_length) ** 2)
    cycle_length_std =  np.sqrt(cycle_length_variance)

    # Return the values
    return cycle_length_variance, cycle_length_std

if __name__ == "__main__":
    show_last_period_info()
    get_period_count()




