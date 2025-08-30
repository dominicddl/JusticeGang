import pandas as pd
import csv

# Your input data (from the first CSV)
input_data = [
    {"feature_id": "1", "feature_name": "Leaderboard system for weekly creators", "feature_description": "Introduce a creator leaderboard updated weekly using internal analytics. Points and rankings are stored in FR metadata and tracked using IMT."},
    {"feature_id": "2", "feature_name": "Minor-safe chat expansion via Jellybean", "feature_description": "We're expanding chat features, but for users flagged by Jellybean certain functions (e.g. media sharing) will be limited. BB and ASL will monitor compliance posture."},
    {"feature_id": "3", "feature_name": "Longform posts with age-based moderation", "feature_description": "Longform post creation is now open to all. However, moderation for underage authors is stricter via Snowcap."},
    {"feature_id": "4", "feature_name": "Creator fund payout tracking in CDS", "feature_description": "Monetization events will be tracked through CDS to detect anomalies in creator payouts DRT rules apply for log trimming."},
    {"feature_id": "5", "feature_name": "Jellybean-based parental notifications for Florida regulation", "feature_description": "To support Florida's Online Protections for Minors law this feature extends the Jellybean parental control framework. Notifications are dispatched to verified parent accounts when a minor attempts to access restricted features. Using IMT the system checks behavioral anomalies against BB models. If violations are detected restrictions are applied in ShadowMode with full audit logging through CDS. Glow flags ensure compliance visibility during rollout phases."},
    {"feature_id": "6", "feature_name": "User behavior scoring for policy gating", "feature_description": "Behavioral scoring via Spanner will be used to gate access to certain tools. The feature tracks usage and adjusts gating based on BB divergence."},
    {"feature_id": "7", "feature_name": "Child abuse content scanner using T5 and CDS triggers", "feature_description": "In line with the US federal law requiring providers to report child sexual abuse content to NCMEC this feature scans uploads and flags suspected materials tagged as T5. Once flagged the CDS auto-generates reports and routes them via secure channel APIs. The logic runs in real-time supports human validation and logs detection metadata for internal audits. Regional thresholds are governed by LCP parameters in the backend."},
    {"feature_id": "8", "feature_name": "Chat content restrictions via LCP", "feature_description": "Enforce message content constraints by injecting LCP rules on delivery. ShadowMode will initially deploy the logic for safe validation. No explicit mention of legal requirements but privacy context is implied."},
    {"feature_id": "9", "feature_name": "Mood-based PF enhancements", "feature_description": "Adjust PF recommendations based on inferred mood signals from emoji usage. This logic is soft-tuned using BB and undergoes quiet testing in ShadowMode."},
    {"feature_id": "10", "feature_name": "Curfew login blocker with ASL and GH for Utah minors", "feature_description": "To comply with the Utah Social Media Regulation Act we are implementing a curfew-based login restriction for users under 18. The system uses ASL to detect minor accounts and routes enforcement through GH to apply only within Utah boundaries. The feature activates during restricted night hours and logs activity using EchoTrace for auditability. This allows parental control to be enacted without user-facing alerts operating in ShadowMode during initial rollout."},
    {"feature_id": "11", "feature_name": "T5 tagging for sensitive reports", "feature_description": "When users report content containing high-risk information it is tagged as T5 for internal routing. CDS then enforces escalation. The system is universal and does not rely on regional toggles or GH routes."},
    {"feature_id": "12", "feature_name": "Regional trial of autoplay behavior", "feature_description": "Enable video autoplay only for users in US. GH filters users while Spanner logs click-through deltas."},
    {"feature_id": "13", "feature_name": "Story resharing with content expiry", "feature_description": "Enable users to reshare stories from others with auto-expiry after 48 hours. This feature logs resharing attempts with EchoTrace and stores activity under BB."},
    {"feature_id": "14", "feature_name": "Custom avatar system with identity checks", "feature_description": "Users can now design custom avatars. For safety T5 triggers block adult-themed assets from use by underage profiles. Age detection uses ASL and logs flow through GH."},
    {"feature_id": "15", "feature_name": "NSP auto-flagging", "feature_description": "This feature will automatically detect and tag content that violates NSP policy. Once flagged Softblock is applied and a Redline alert is generated if downstream sharing is attempted."},
    {"feature_id": "16", "feature_name": "Unified retention control via DRT & CDS", "feature_description": "Introduce a data retention feature using DRT thresholds ensuring automatic log deletion across all regions. CDS will continuously audit retention violations triggering EchoTrace as necessary. Spanner logic ensures all platform modules comply uniformly."},
    {"feature_id": "17", "feature_name": "Video upload limits for new users", "feature_description": "Introduce limits on video uploads from new accounts. IMT will trigger thresholds based on BB patterns. These limitations are partly for platform safety but without direct legal mapping."},
    {"feature_id": "18", "feature_name": "Content visibility lock with NSP for EU DSA", "feature_description": "To meet the transparency expectations of the EU Digital Services Act we are introducing a visibility lock for flagged user-generated content labeled under NSP. When such content is detected, a soft Softblock is applied and GH ensures enforcement is restricted to the EU region only. EchoTrace supports traceability and Redline status can be triggered for legal review. This feature enhances accountability and complies with Article 16's removal mechanisms."},
    {"feature_id": "19", "feature_name": "Age-specific notification controls with ASL", "feature_description": "Notifications will be tailored by age using ASL allowing us to throttle or suppress push alerts for minors. EchoTrace will log adjustments and CDS will verify enforcement across rollout waves."},
    {"feature_id": "20", "feature_name": "Canada-first PF variant test", "feature_description": "Launch a PF variant in CA as part of early experimentation. Spanner will isolate affected cohorts and Glow flags will monitor feature health."}
]

# Your output data (from your message)
output_data = [
    ["No", "0.9", "This feature introduces a leaderboard system for creators but does not indicate any legal or regulatory requirements being triggered. It focuses on engagement tracking and analytics.", "", "Introduce a creator leaderboard updated weekly using internal analytics."],
    ["Needs human review", "0.6", "Expansion of minor-safe chat could intersect with state-level child online protection laws. However, no explicit mention of compliance with California, Florida, or Utah statutes is given.", "", "for users flagged by Jellybean certain functions (e.g. media sharing) will be limited."],
    ["Needs human review", "0.5", "Stricter moderation for underage authors might relate indirectly to child protection laws, but the description does not map explicitly to a known regulation.", "", "moderation for underage authors is stricter via Snowcap."],
    ["No", "0.9", "This is about creator fund payout tracking. No identified regulatory requirements concerning minors, reporting, or DSA obligations.", "", "Monetization events will be tracked through CDS."],
    ["Yes", "0.95", "Explicitly references Florida's Online Protections for Minors law and implements parental notifications in line with that requirement.", "Florida law", "To support Florida's Online Protections for Minors law this feature extends the Jellybean parental control framework."],
    ["Needs human review", "0.6", "Behavioral scoring could indirectly raise compliance issues if used for minors, but no explicit regulatory reference is made.", "", "Behavioral scoring via Spanner will be used to gate access to certain tools."],
    ["Yes", "1.0", "Directly implements scanning and reporting to NCMEC, fulfilling U.S. legal obligations for child sexual abuse content detection and reporting.", "US NCMEC reporting law", "this feature scans uploads and flags suspected materials tagged as T5. Once flagged the CDS auto-generates reports... to NCMEC."],
    ["Needs human review", "0.5", "Content restrictions are introduced but without explicit reference to DSA or state laws. Privacy and safety contexts are implied.", "", "Enforce message content constraints by injecting LCP rules on delivery."],
    ["No", "0.9", "Mood-based PF enhancements adjust recommendations based on emoji usage. This has no regulatory mapping.", "", "Adjust PF recommendations based on inferred mood signals from emoji usage."],
    ["Yes", "0.95", "Explicitly implements Utah's Social Media Regulation Act by applying curfew-based login restrictions for minors within Utah.", "Utah law", "To comply with the Utah Social Media Regulation Act we are implementing a curfew-based login restriction for users under 18."],
    ["Needs human review", "0.6", "T5 tagging is used for sensitive content escalation, which could overlap with child abuse reporting, but no explicit NCMEC or DSA reference is given.", "", "When users report content containing high-risk information it is tagged as T5 for internal routing."],
    ["No", "0.9", "Regional autoplay trial is limited to the US but is not tied to a known regulatory requirement.", "", "Enable video autoplay only for users in US."],
    ["No", "0.9", "Story resharing with expiry is a platform safety measure, not mapped to external regulations.", "", "Enable users to reshare stories from others with auto-expiry after 48 hours."],
    ["Needs human review", "0.6", "Custom avatar system applies ASL and T5 triggers to restrict minors from adult content. This could intersect with child protection standards but lacks explicit mapping.", "", "T5 triggers block adult-themed assets from use by underage profiles."],
    ["Needs human review", "0.6", "NSP policy enforcement is mentioned but no explicit link to DSA, state, or federal laws.", "", "This feature will automatically detect and tag content that violates NSP policy."],
    ["No", "0.85", "Data retention controls are internal compliance mechanisms with no explicit external law reference.", "", "Introduce a data retention feature using DRT thresholds."],
    ["No", "0.9", "Video upload limits for new users relate to platform safety and abuse prevention, not legal requirements.", "", "Introduce limits on video uploads from new accounts."],
    ["Yes", "0.95", "Explicitly references EU Digital Services Act (DSA) with visibility lock and enforcement mechanisms, ensuring compliance with Article 16.", "DSA", "To meet the transparency expectations of the EU Digital Services Act we are introducing a visibility lock for flagged user-generated content."],
    ["Needs human review", "0.6", "Age-specific notification controls might intersect with California's Protecting Our Kids law, but no explicit citation is made.", "", "Notifications will be tailored by age using ASL allowing us to throttle or suppress push alerts for minors."],
    ["No", "0.9", "Canada-first PF variant test is a regional experiment unrelated to the listed regulations.", "", "Launch a PF variant in CA as part of early experimentation."]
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
df.to_csv("complete_training_train_dataset.csv", index=False, quoting=csv.QUOTE_ALL)

print("Complete training dataset created with 20 examples!")
print("Columns:", df.columns.tolist())
print("\nFirst few rows:")
print(df.head(3))