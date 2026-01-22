import pandas as pd

# Step 1: Read existing CSV
file_path = "crop_dataset_with_ratio.csv"  # Your CSV file
existing_df = pd.read_csv(file_path)

# Step 2: New intercropping water guideline data
new_data = [
    ["Paddy/Groundnut & Blackgram/Redgram",
     "Paddy: wet with shallow water; Pulses/Groundnut: moist only",
     "Maintain shallow water for paddy and drain excess water from pulses/groundnut",
     "Keep shallow water for paddy; pulses and groundnut should be moist, never flooded"],

    ["Paddy & Blackgram",
     "Wet soil with very shallow standing water (2–3 cm)",
     "Avoid deep flooding; drain excess water",
     "Keep paddy wet, but do not flood—blackgram will suffer"],

    ["Cotton & Blackgram",
     "Moist soil, no standing water",
     "Irrigate once in 7–10 days; avoid waterlogging",
     "Soil should be moist; standing water damages both crops"],

    ["Tea/Coffee & Cardamom/Banana",
     "Always moist soil; never dry or waterlogged",
     "Frequent light irrigation with good drainage",
     "Soil should stay moist every day; excess water must drain fast"],

    ["Coconut & Pulses",
     "Wet around coconut basin; moist soil for pulses",
     "Water coconut basin well; avoid flooding pulses",
     "Water coconut well, but keep pulses only moist"],

    ["Groundnut & Redgram",
     "Moist soil, no standing water",
     "Irrigate once in 6–7 days; avoid waterlogging",
     "Soil should be wet, not muddy; standing water is harmful"]
]

columns = ["Cropping_System", "Soil_Water_Level", "Irrigation_Rule", "Farmer_Message"]
new_df = pd.DataFrame(new_data, columns=columns)

# Step 3: Combine datasets
combined_df = pd.concat([existing_df, new_df], ignore_index=True)

# Step 4: Remove duplicates based on Cropping_System
combined_df = combined_df.drop_duplicates(subset="Cropping_System", keep="last")

# Step 5: Save updated CSV
combined_df.to_csv(file_path, index=False)

print("✅ Dataset updated successfully as CSV!")
