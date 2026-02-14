import pandas as pd


# Load dataset
FILE_PATH = "timeline.csv"
df = pd.read_csv(FILE_PATH)


def generate_crop_advisory(crop_name):

    crop = df[df["crop_name"].str.lower() == crop_name.lower()]

    if crop.empty:
        return "Selected crop is not available in the advisory database."

    c = crop.iloc[0]

    advisory = (
        f"Crop Advisory for {c['crop_name'].title()}:\n\n"

        f"The crop should be sown between {c['sowing_start']} and {c['sowing_end']} "
        f"during the {c['season']} season.\n "

        f"It has an average crop duration of about {int(c['crop_duration_days'])} days "
        f"and will be ready for harvest from {c['harvest_start']} to {c['harvest_end']}.\n "

        f"The total water requirement is approximately {int(c['water_requirement_mm'])} mm. "
        f"Irrigation should be provided at intervals of {c['irrigation_interval_days']} days.\n "

        f"This crop has {c['drought_tolerance']} drought tolerance, "
        f"therefore irrigation should be managed accordingly.\n "

        f"Farmers should regularly monitor the field for pests such as {c['common_pests']} "
        f"and diseases like {c['common_diseases']}.\n "

        f"Timely irrigation, balanced fertilization, and proper crop protection measures "
        f"will help in achieving better yield.\n"
    )

    return advisory


# Example usage
if __name__ == "__main__":

    crop = input("Enter suggested crop name: ")
    result = generate_crop_advisory(crop)

    print("\n" + result)
