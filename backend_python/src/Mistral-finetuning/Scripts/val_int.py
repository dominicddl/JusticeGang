import pandas as pd
import csv

# Your NEW input data
input_data = [
    {"feature_id": "1", "feature_name": "New user rewards via NR profile suggestions", "feature_description": "At onboarding, users will receive NR-curated profiles to follow for faster network building. A/B testing will use Spanner."},
    {"feature_id": "2", "feature_name": "Friend suggestions with underage safeguards", "feature_description": "New suggestion logic uses PF to recommend friends, but minors are excluded from adult pools using ASL and CDS logic. EchoTrace logs interactions in case future policy gates are needed."},
    {"feature_id": "3", "feature_name": "Universal PF deactivation on guest mode", "feature_description": "By default, PF will be turned off for all users browsing in guest mode."},
    {"feature_id": "4", "feature_name": "South Korea dark theme A/B experiment", "feature_description": "A/B test dark theme accessibility for users in South Korea. Rollout is limited via GH and monitored with FR flags."},
    {"feature_id": "5", "feature_name": "PF default toggle with NR enforcement for California teens", "feature_description": "As part of compliance with California's SB976, the app will disable PF by default for users under 18 located in California. This default setting is considered NR to override, unless explicit parental opt-in is provided. Geo-detection is handled via GH, and rollout is monitored with FR logs. The design ensures minimal disruption while meeting the strict personalization requirements imposed by the law."}
]

# Your NEW output data
output_data = [
    ["No", "0.9", "This is a standard onboarding feature focused on user engagement and growth. It involves A/B testing but does not reference any legal or regulatory requirements.", "", "At onboarding, users will receive NR-curated profiles to follow for faster network building. A/B testing will use Spanner."],
    ["Needs human review", "0.7", "Safeguarding minors by excluding them from adult pools is a strong child safety measure. This likely aligns with the intent of various state-level laws (e.g., CA, FL, UT) protecting minors online, but it does not explicitly cite a specific regulation.", "", "minors are excluded from adult pools using ASL and CDS logic."],
    ["No", "0.9", "This is a platform design choice for guest users. Disabling a personalization algorithm for non-logged-in users does not map to a known regulatory requirement.", "", "By default, PF will be turned off for all users browsing in guest mode."],
    ["No", "0.9", "This is a regional A/B test for a UI/UX feature (dark theme). There are no known regulations mandating or governing theme accessibility experiments.", "", "A/B test dark theme accessibility for users in South Korea. Rollout is limited via GH and monitored with FR flags."],
    ["Yes", "0.95", "Explicitly references California's SB976 and implements a specific technical control (disabling PF by default for minors) to comply with that law. The use of GH for geo-detection confirms the regional scope of the compliance feature.", "California SB976", "As part of compliance with California's SB976, the app will disable PF by default for users under 18 located in California."]
]

# Combine the data
combined_data = []
for i, (input_row, output_row) in enumerate(zip(input_data, output_data)):
    combined_row = {
        "feature_id": input_row["feature_id"],
        "feature_name": input_row["feature_name"],
        "feature_description": input_row["feature_description"],
        "flag": output_row[0],
        "confidence": output_row[1],
        "reasoning": output_row[2],
        "related_regulations": output_row[3],
        "evidence": output_row[4]
    }
    combined_data.append(combined_row)

# Create DataFrame and save to CSV
df = pd.DataFrame(combined_data)
df.to_csv("complete_training_val_dataset.csv", index=False, quoting=csv.QUOTE_ALL)

print("Complete training dataset created with 5 examples!")
print("Columns:", df.columns.tolist())
print("\nAll rows:")
print(df)