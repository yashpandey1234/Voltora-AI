
{
  "account_number": "ACC10000123",
  "email_address": "consumer@example.com",
  "password": "StrongPassword123",
  "role": "consumer"
}


{
  "account_number": "ACC10000123",
  "password": "StrongPassword123"
}


# Consumer submits a meter reading

{
  "account_number": "ACC10000123",
  "meter_serial": "MTR-AB-100001",
  "consumer_category": "domestic",
  "billing_period": "2026-06",
  "sanctioned_load_kw": 5,
  "cycle_days": 30,
  "previous_reading": 1000,
  "current_reading": 1250,
  "read_type": "actual",
  "read_date": "2026-06-30"
}


# Consumer retrieves one reading

{
  "reading_id": "RDG00000001",
  "account_number": "ACC10000123",
  "consumer_category": "domestic",
  "units_consumed": 250,
  "energy_charge_inr": 1085,
  "fixed_charge_inr": 250,
  "net_bill_inr": 1389.25,
  "is_billable": true,
  "refusal_reasons": []
}

# Consumer replaces a reading

{
  "account_number": "ACC10000123",
  "meter_serial": "MTR-AB-100001",
  "consumer_category": "domestic",
  "billing_period": "2026-07",
  "sanctioned_load_kw": 5,
  "cycle_days": 30,
  "previous_reading": 1250,
  "current_reading": 1510,
  "read_type": "actual",
  "read_date": "2026-07-31"
}
# Consumer deletes a reading

# DELETE /api/v1/readings/RDG00000001

# Consumer lists readings

# Run screening as consumer or inspector

{
  "account_number": "ACC10000123",
  "meter_serial": "MTR-AB-100001",
  "consumer_category": "domestic",
  "billing_period": "2026-06",
  "sanctioned_load_kw": 5,
  "cycle_days": 30,
  "previous_reading": 1000,
  "current_reading": 1250,
  "read_type": "actual",
  "read_date": "2026-06-30",
  "units_consumed": 250,
  "twelve_month_average_units": 210,
  "same_month_last_year_units": 205,
  "consecutive_estimated_reads": 0,
  "days_since_actual_read": 30,
  "neighbourhood_average_units": 220,
  "arrears_inr": 0,
  "payment_defaults_last_year": 0,
  "seal_check_result": "intact",
  "meter_make": "Secure",
  "division": "North",
  "meter_install_date": "2023-01-15",
  "cycle_end_date": "2026-06-30"
}

# Ask the assistant

{
  "question": "My monthly electricity consumption is 467 units, compared to my 12-month average of 302.5 units and neighbourhood average of 310 units. Please calculate the percentage increase, explain possible reasons for this increase, and give me five practical recommendations to reduce my electricity bill. Do not assume electricity theft or meter tampering without evidence.",
  "consumer_category": "domestic", 
  "billing_period": "2026-06",
  "thread_id": "consumer-high-bill-test-002"
}
# Update case status

{
  "wanted_status": "assigned",
  "noted_by": "je/1180"
}
# Release held assistant response

# Check backend status








# Feature	Consumer	Inspector
# Sign up	✅	✅*
# Sign in	✅	✅
# Dashboard	✅	✅
# Backend health	✅	✅
# Submit reading	✅	✅
# List readings	✅	✅
# Search reading	✅	✅
# Replace reading	—	✅
# Delete reading	—	✅
# ML screening	✅	✅
# AI assistant	✅	✅
# Change case status	—	✅
# Release assistant thread	—	✅
# CSV export	✅	✅

























{
  "account_number": "ACC10000123",
  "meter_serial": "MTR-AB-123456",
  "consumer_category": "domestic",
  "billing_period": "2026-06",
  "sanctioned_load_kw": 3.0,
  "cycle_days": 30,
  "previous_reading": 14208,
  "current_reading": 14675,
  "read_type": "actual",
  "read_date": "2026-06-14",
  "units_consumed": 467,
  "twelve_month_average_units": 302.5,
  "same_month_last_year_units": 290,
  "consecutive_estimated_reads": 0,
  "days_since_actual_read": 0,
  "neighbourhood_average_units": 310,
  "arrears_inr": 0,
  "payment_defaults_last_year": 0,
  "seal_check_result": "intact",
  "meter_make": "Secure",
  "division": "North",
  "meter_install_date": "2019-04-02",
  "cycle_end_date": "2026-06-14"
}



{
  "account_number": "ACC10000123",
  "email_address": "yashpandey750@gmail.com",
  "password": "Yash@123",
  "role": "consumer"
}

{
  "account_number": "ACC10000124",
  "email_address": "yashpandey750@gmail.com",
  "password": "Yash@123",
  "role": "consumer"
}
{
  "question": "My monthly electricity consumption is 467 units, compared to my 12-month average of 302.5 units and neighbourhood average of 310 units. Please calculate the percentage "
  "increase, explain possible reasons for this increase, and give me five practical recommendations to reduce my electricity bill. Do not assume electricity theft or meter tampering without evidence.",
  "consumer_category": "domestic",
  "billing_period": "2026-06",
  "thread_id": "consumer-high-bill-test-002"
}




{
  "question": "My electricity bill has increased significantly this month. My consumption is 520 units compared to my average of 280 units. Please calculate the percentage increase, explain five possible reasons, and suggest practical ways to reduce my electricity bill.",
  "consumer_category": "domestic",
  "billing_period": "2026-07",
  "thread_id": "random-test-2026-001"
}