METERMIND - ELECTRICITY BILLING DETECTION AND CONSUMER ASSISTANT



PROBLEM STATEMENT

MeterMind is an electricity distribution company that bills twenty-five thousand low-tension connections across five divisions. Every billing cycle a meter reader records a reading, and the company prices it by hand against a tariff order that changes each financial year. Its billing clerks apply the slab table, the fixed charge, the electricity duty and the rebate in whatever order each of them learned, and a reading that cannot have happened is argued over rather than refused. Its vigilance team has no way to rank which of five thousand suspect readings deserves an inspection first, and a case wrongly sent to vigilance costs the company a consumer. Its grievance desk opens every complaint itself, and the wording that decides a bill is published across twelve separate tariff orders, several of which have been superseded while the versions they replaced still govern the cycles billed under them.

The company requires a single platform that prices a reading against the schedule in force, serves that domain over an authenticated web service, sorts suspect readings by what a trained model expects of them, reads incoming complaints without a person opening each one, answers a question out of the tariff order that was actually in force in the billing period asked about, and puts a consumer assistant behind one endpoint that can reach every earlier day as a tool and stop for an inspector when it should.



OBJECTIVE

Build the MeterMind platform across thirty-eight days, each day extending what the previous days produced.

Begin with the billing domain in plain Python - the units a meter recorded, the telescopic and non-telescopic slab tables, the fixed charge on the sanctioned load, the electricity duty and the means-tested rebate - and grow it into a package with validated entities and a connection hierarchy. Clean the reading book into a modelling dataset, load it into a database, and expose the domain through a FastAPI service protected by token authentication, role rules and a case status ladder.

Train and compare exception classification models on a shared preparation pipeline, choose a champion by cross-validation, derive three columns the book does not carry, choose an operating rule on cost rather than on accuracy, and sort the flagged readings into the five queues a distribution company works.

Turn the complaint corpus into structured fact: clean it, classify category and urgency with a trained model, score sentences by attention to summarise a thread, and send that summary to a language model for a reading no counting can produce. Extract the account numbers and meter serials a consumer quotes, check them against the register, run the corpus in batch, and escalate the complaints a supervisor must see today.

Index the tariff orders into a ChromaDB vector store with the metadata that dates them, answer questions only from retrieved extracts with every citation resolved, and narrow retrieval to the order in force in the billing period asked about. Finally, wrap four earlier days as tools, drive them with a graph of agents that triage, plan, gather, draft, check and answer, hold a run for an inspector where the platform must not answer alone, and expose the whole assistant as an authenticated endpoint on the service built in weeks two and three.



FILE STRUCTURE







DATASET DESCRIPTION

Every file below is supplied in the data folder, is read only, and is never written to by any day.



DATASET INVENTORY



reading_book_train.csv

The reading book with the exception attached, used to train and compare the models of Weeks 3 to 5. The file is deliberately unclean: it carries four categories the company does not bill at all - temp, misc, streetlight and industial, read dates in four different shapes and sometimes not at all, identifiers that fail their published format, cycle lengths no cycle may run, and consumption no sanctioned load could draw. Cleaning it is the task of Week 2 Day 1, after which 28,021 rows survive and 1,979 are rejected with the reason each was rejected for.

SCHEMA





SAMPLE RECORDS





reading_book_predict.csv

The readings waiting to be classified, carrying every column of the training book except exception_class, which is the column the model exists to supply. Identifiers run from RDG30000000. Week 4 Day 5 sorts these into the five investigation queues.

SCHEMA





SAMPLE RECORDS





connection_register.csv

Every connection on the books, one row each, keyed by account number. Week 6 Day 3 checks against it the account numbers and meter serials a consumer quotes in a complaint.

SCHEMA





SAMPLE RECORDS





complaint_messages.csv

One complaint each, as received. The text carries the quoted reply, the greeting, the sign-off and the signature block a real message carries, and removing them is the task of Week 5 Day 4. Both label columns are used by the classifiers of Week 5 Day 5.

SCHEMA



SAMPLE RECORDS





message_threads.csv

600 complaint threads across 2,693 turns, one row per turn, ordered by turn number within each thread. Week 6 Day 1 summarises a whole thread from these turns.

SCHEMA





SAMPLE RECORDS





tariff_orders

Twelve tariff orders as PDF documents, four financial years by three consumer categories, with two mid-year amendments among them. Their windows tile 2024-04-01 to 2027-03-31 without a gap and without an overlap, so exactly one order is in force for any category on any date. Each carries the same twelve sections, among them ENERGY CHARGE, FIXED CHARGE, ELECTRICITY DUTY, SUBSIDY AND REBATE and UNAUTHORISED USE OF ELECTRICITY.



INVENTORY





tariff_orders_manifest.json

A list of twelve entries, one per order. Week 6 Day 5 loads only the documents this file names, and Week 7 Day 3 reads effective_from and effective_to to decide which order was in force in the period asked about.

SCHEMA





SAMPLE RECORDS





retrieval_evaluation_set.json

148 questions, each with the order and the section that answers it. 37 distinct question-and-category pairs are asked across different billing periods, so the same question has different answers depending on the period, and every one of them is answered by at least two different orders. Week 7 Days 2 and 3 are measured against this file.

SCHEMA





SAMPLE RECORDS





WEEK 1



=============== WEEK 1 DAY 1 TASK ===============



MODULE: scripts/day01_bill_from_reading.py

A single script with no functions and no classes, written entirely at the top level of the file. It reads one meter reading from the terminal, prices it against the domestic schedule, prints the figures it derived, and ends with a decision followed by every rule the reading breaks.

The pricing order introduced here - the units the meter recorded, the telescopic slab table, the fixed charge on the sanctioned load, the electricity duty, then the rebate - governs the whole platform. It returns as named functions on Week 1 Day 2, moves into metermind/core/tariff_calculations.py on Week 1 Day 3, and is what the service of Week 2 answers with.



CONSTANTS FROM config/constants.py

None are imported. The schedule this day needs is the one config/constants.py already holds, in SLAB_TABLE_INR_BY_CATEGORY, FIXED_CHARGE_INR_PER_KW_BY_CATEGORY, ELECTRICITY_DUTY_PERCENT_BY_CATEGORY, SUBSIDY_INR_PER_UNIT_BY_CATEGORY and SUBSIDY_QUALIFYING_UNITS_BY_CATEGORY, and the file is supplied pre-loaded, so the figures can be read from it. On this day they are written into the script by hand; from Week 1 Day 3 the platform imports them.



SCRIPT: scripts/day01_bill_from_reading.py

FUNCTION SIGNATURE

None. The day has no functions and no classes; every statement is written at the top level
of the file.
PARAMETERS

None. The script takes its seven values from standard input, described under INPUT AND OUTPUT below.

PURPOSE

Prices one domestic meter reading typed at the terminal and reports the figures it derived, the amount payable, and every reason the reading would be refused.

REQUIREMENTS

Read seven values from standard input, one to a line, in the order given under INPUT AND OUTPUT: account_number, sanctioned_load_kw, cycle_days, previous_reading, current_reading, arrears_inr and late_payment_surcharge_percent. Settle account_number to upper case with surrounding whitespace removed.
Hold the domestic schedule by hand: four consumption blocks with their own limits and rates, a fixed charge for each kilowatt sanctioned, an electricity duty as a percentage of the energy charge, a rebate for each unit used where consumption qualifies for it, and the consumption at or under which it qualifies.
Work out the most a connection of this load could physically draw across the cycle, from the sanctioned load, the hours in a day, the days in the cycle and the allowance a meter is given over its sanctioned load. This figure decides both a rollover and a refusal, so it is derived once.
Report units_consumed as the difference between the two readings where the meter went forward. Where the current reading is below the previous one, the meter has either rolled past its last digit and started again or it has gone backwards, and only the first of those is billable: a rollover is credited when the previous reading plus what the connection could draw would have reached the meter's ceiling, and nothing else is.
Charge the consumption TELESCOPICALLY: every block is charged at its own rate, and only the units falling inside a block are charged at that block's rate. A cycle of four hundred and sixty-seven units is not four hundred and sixty-seven units at the top rate.
Report fixed_charge_inr from the sanctioned load rather than from the units, so a connection that used nothing still carries it.
Report electricity_duty_inr as the published percentage of the energy charge alone, not of the whole bill.
The rebate is means-tested by consumption. A cycle at or under the qualifying figure earns the per-unit rebate on every unit it used; a cycle one unit above it earns nothing at all.
Report current_demand_inr as the energy charge plus the fixed charge plus the duty, less the rebate, and never below zero.
Report the surcharge as the published percentage of the arrears, and amount_payable_inr as the current demand plus the arrears plus that surcharge.
Print one labelled line for each of the nine reported figures, in this order: account_number, units_consumed, energy_charge_inr, fixed_charge_inr, electricity_duty_inr, the rebate, current_demand_inr, the surcharge and amount_payable_inr. Units are rounded to one decimal place and every rupee figure to two before printing, and each is printed as the number itself - a figure that rounds to 280.0 prints as 280.0, not as 280.00.
Those nine are the figures the day is judged on. Whatever is worked out along the way to them - the units falling in each block, the physical maximum, the count of broken rules - is named as the writer of the script sees fit, and nothing later in the platform reads any of it.
Refuse the reading when the meter went backwards without a rollover explaining it, when the consumption is above what the sanctioned load could physically draw, or when the billing cycle is outside the length a cycle may run.
Print a separate line beginning Rejected: for every rule broken, each naming the figure it failed against and the limit it failed, so that the line can be read on its own without the reading beside it.
Print exactly one closing line: Reading is billable where nothing is broken, and a line stating the reading is not billable together with how many reasons were found where something is.
RETURNS

Nothing. The result of the day is what the script prints.



INPUT AND OUTPUT

INPUT

Seven values typed at the terminal, one to a line, in this order. No data file is read.

account_number - Text. The connection billed, in the shape ACC10000000.

sanctioned_load_kw - Float. The load the connection is sanctioned for, in kilowatts.

cycle_days - Integer. Days in the billing cycle.

previous_reading - Float. What the meter showed at the start of the cycle.

current_reading - Float. What the meter shows now.

arrears_inr - Float. What the account already owes, in rupees.

late_payment_surcharge_percent - Float. The surcharge charged on those arrears, as a percentage.



CONSOLE INPUT

The seven values below are typed at the terminal, one to a line, in this order. The script prints no prompt for them, so nothing appears between them.

ACC10000123
3
30
14208
14675
340
2
A domestic connection of 3 kW read over a 30 day cycle, the meter moving from 14208.0 to 14675.0, against arrears of 340.00 rupees carrying a 2 percent surcharge.



RUN COMMAND

python3 scripts/day01_bill_from_reading.py


CONSOLE OUTPUT

Account number: ACC10000123
Units consumed: 467.0
Energy charge: 2575.7
Fixed charge: 150.0
Electricity duty: 128.78
Rebate: 0.0
Current demand: 2854.48
Late payment surcharge: 6.8
Amount payable: 3201.28
Reading is billable
The transcript above is the format to produce. The test cases read the figures rather than the lines, so a label worded differently or spaced differently is not a failure - but every figure shown must appear, rounded as stated above and printed as the number itself. One line is read for its wording as well: a refusal of a reading that went backwards has to say so in words a reader can act on.



GENERATED FILES

None.



=============== WEEK 1 DAY 2 TASK ===============



MODULE: scripts/day02_bill_pricing.py

The same pricing as Week 1 Day 1, now expressed as six named calculations and one class rather than as a run of top-level statements, and covering all three consumer categories rather than the domestic one alone.

The class holds the reading and prices it. Its method derives its answer from the six calculations rather than repeating the arithmetic, so a change to a calculation reaches the class without being copied into it. All six calculations move into the package on Week 1 Day 3 and the class is replaced by the connection hierarchy on Week 1 Day 4; the names given here are the names those later days keep.



CONSTANTS FROM config/constants.py

None. This day declares its own constants at the top of the script, as follows.

UNLIMITED_UNITS - Integer. The upper limit written against a block that has no upper limit, so every block can be held in the same shape.

SLAB_RATES_INR - Dictionary. The block table for each consumer category, each block a pair of an upper limit in units and a rate in rupees a unit. Its keys are also the catalogue of categories the company bills.

TELESCOPIC_CATEGORIES - Tuple. The categories charged block by block. A category not named here is charged the other way, described under slab_energy_charge.

FIXED_CHARGE_PER_KW_INR - Dictionary. The fixed charge for each kilowatt sanctioned, for the categories billed by kilowatt.

FIXED_CHARGE_PER_HORSEPOWER_INR - Float. The fixed charge for each horsepower, for the category billed by horsepower.

HORSEPOWER_PER_KILOWATT - Float. The conversion between the two.

ELECTRICITY_DUTY_PERCENT - Dictionary. The duty each category carries, as a percentage of the energy charge.

REBATE_PER_UNIT_INR - Dictionary. The rebate each category earns for each unit used, where it qualifies.

REBATE_QUALIFYING_UNITS - Dictionary. The consumption at or under which each category qualifies for its rebate.

METER_CEILING_UNITS - Integer. The reading at which a meter rolls past its last digit and starts again.



The same nine figures appear in config/constants.py under the names SLAB_TABLE_INR_BY_CATEGORY, FIXED_CHARGE_INR_PER_KW_BY_CATEGORY, FIXED_CHARGE_INR_PER_HORSEPOWER, HORSEPOWER_PER_KILOWATT, ELECTRICITY_DUTY_PERCENT_BY_CATEGORY, SUBSIDY_INR_PER_UNIT_BY_CATEGORY, SUBSIDY_QUALIFYING_UNITS_BY_CATEGORY, METER_ROLLOVER_UNITS and UNLIMITED_UNITS. The platform starts reading them on Week 1 Day 3.



FUNCTION: units_consumed

FUNCTION SIGNATURE

units_consumed(previous_reading, current_reading, physical_maximum_units)
PARAMETERS

previous_reading - Float. What the meter showed at the start of the cycle.

current_reading - Float. What the meter shows now.

physical_maximum_units - Float. The most this connection could physically have drawn across the cycle, worked out by the caller.

PURPOSE

Returns the units the cycle used, reading a meter that has rolled past its last digit as a rollover rather than as a mistake.

REQUIREMENTS

Where the meter went forward, the units are the difference between the two readings.
Where the current reading is below the previous one, two different things may have happened and only one of them is billable. Credit a rollover when the previous reading plus what the connection could physically draw would have reached the meter's ceiling, and count the units the meter recorded on both sides of that ceiling.
Where no rollover explains it, the meter has gone backwards and the cycle used nothing.
RETURNS

A float, the units consumed.



FUNCTION: slab_energy_charge

FUNCTION SIGNATURE

slab_energy_charge(consumer_category, units)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

units - Float. The units the cycle used.

PURPOSE

Returns the energy charge for a cycle, under whichever of the two block conventions the category is billed by.

REQUIREMENTS

A TELESCOPIC category is charged block by block: only the units falling inside a block are charged at that block's rate, and every block below is charged at its own.
A NON-TELESCOPIC category is charged at one rate: the whole consumption is charged at the rate of the block it lands in. One unit past a block boundary therefore reprices the entire cycle, and that is intended.
Which convention a category is billed by is decided by TELESCOPIC_CATEGORIES, never by the category's name written into the arithmetic.
A category with one block and one rate must come out the same way under either reading.
RETURNS

A float, the energy charge in rupees.



FUNCTION: apply_fixed_charge

FUNCTION SIGNATURE

apply_fixed_charge(consumer_category, sanctioned_load_kw)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

sanctioned_load_kw - Float. The load the connection is sanctioned for, in kilowatts.

PURPOSE

Returns the fixed charge the connection carries, from its sanctioned load rather than from what it used.

REQUIREMENTS

Two categories are billed for each kilowatt sanctioned, at their own published rate.
The agricultural category is billed for each horsepower instead, so the sanctioned load is converted before the rate is applied. Billing an agricultural connection by the kilowatt is a different bill, not a rounding difference.
A connection that used nothing at all still carries this charge.
RETURNS

A float, the fixed charge in rupees.



FUNCTION: apply_electricity_duty

FUNCTION SIGNATURE

apply_electricity_duty(consumer_category, energy_charge_inr)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

energy_charge_inr - Float. The energy charge already worked out for the cycle.

PURPOSE

Returns the electricity duty the cycle carries.

REQUIREMENTS

The duty is the category's published percentage of the energy charge alone. It is not charged on the fixed charge and it is not charged on the whole bill.
A category whose published duty is zero carries none.
RETURNS

A float, the duty in rupees.



FUNCTION: apply_subsidy

FUNCTION SIGNATURE

apply_subsidy(consumer_category, units)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

units - Float. The units the cycle used.

PURPOSE

Returns the rebate the cycle earns, which is means-tested by consumption rather than tapered.

REQUIREMENTS

A cycle at or under the category's qualifying consumption earns the per-unit rebate on every unit it used.
A cycle one unit above that figure earns nothing at all. There is no taper and no partial rebate.
A category whose qualifying consumption is zero never earns one.
RETURNS

A float, the rebate in rupees.



FUNCTION: net_bill_amount

FUNCTION SIGNATURE

net_bill_amount(consumer_category, units, sanctioned_load_kw)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

units - Float. The units the cycle used.

sanctioned_load_kw - Float. The load the connection is sanctioned for, in kilowatts.

PURPOSE

Returns what the cycle costs, assembled from the four calculations above.

REQUIREMENTS

The four charges are obtained by calling the four calculations above, never by repeating their arithmetic here.
The energy charge, the fixed charge and the duty are added, and the rebate is taken off.
A bill is never negative. The agricultural category earns a rebate larger than its tariff, so a small agricultural cycle reaches zero and stops there.
RETURNS

A float, the amount in rupees.



CLASS: MeterReading

One reading, held as an object, able to price itself. Two members in all: a constructor and one method.



CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, account_number, consumer_category, sanctioned_load_kw, cycle_days,
         previous_reading, current_reading)
PARAMETERS

account_number - Text. The connection billed.

consumer_category - Text. domestic, commercial or agricultural.

sanctioned_load_kw - Float. The load the connection is sanctioned for, in kilowatts.

cycle_days - Integer. Days in the billing cycle.

previous_reading, current_reading - Float. What the meter showed at each end of the cycle.

PURPOSE

Holds one reading's fields as attributes of the object, under the same names the reading book uses.

REQUIREMENTS

The six values are held as attributes under the names they were given. The same names are used by the file storage of Week 1 Day 3 and by the entities of Week 1 Day 4.
RETURNS

Nothing. A constructor.



METHOD: price

FUNCTION SIGNATURE

price(self)
PARAMETERS

None beyond self.

PURPOSE

Returns what this reading used and what it costs.

REQUIREMENTS

The most this connection could physically draw across the cycle is worked out from its own sanctioned load, the hours in a day, its own cycle length and the allowance a meter is given over its sanctioned load.
The units and the amount are obtained by calling units_consumed and net_bill_amount, not by repeating what they do.
RETURNS

A tuple of two floats: the units consumed, and the amount in rupees.



MAIN BLOCK

Reads eight values from standard input, prices the reading through the class, and prints seven labelled lines. The block runs only when the file is run directly, so importing the module for its calculations prints nothing.



INPUT AND OUTPUT

INPUT

Eight values typed at the terminal, one to a line, in this order. No data file is read.

account_number - Text. The connection billed. Settled to upper case with surrounding whitespace removed.

consumer_category - Text. Settled to lower case with surrounding whitespace removed.

sanctioned_load_kw - Float. The sanctioned load in kilowatts.

cycle_days - Integer. Days in the billing cycle.

previous_reading, current_reading - Float. What the meter showed at each end of the cycle.

arrears_inr - Float. What the account already owes, in rupees.

late_payment_surcharge_percent - Float. The surcharge charged on those arrears, as a percentage.



CONSOLE INPUT

The eight values below are typed at the terminal, one to a line - the same seven as Week 1 Day 1, with the consumer category second.

ACC10000123
domestic
3
30
14208
14675
0
0


RUN COMMAND

python3 scripts/day02_bill_pricing.py


CONSOLE OUTPUT

Account number: ACC10000123
Consumer category: domestic
Units consumed: 467.0
Energy charge: 2575.7
Fixed charge: 150.0
Current demand: 2854.48
Amount payable: 2854.48
Run it a second time with a commercial connection of 30 kW whose meter moved from 99500 to 300 over a 30 day cycle, and the rollover is read as a rollover: the cycle used 800 units, not a negative number.



GENERATED FILES

None.



=============== WEEK 1 DAY 3 TASK ===============



The platform becomes a package. The pricing written twice as loose statements is moved into it once, under names every later week imports, and the first file is written to disk.



MODULE: metermind/core/exceptions.py

The error hierarchy the whole platform raises from. Every failure the platform is allowed to have is one of these, so a caller may catch the parent and be certain nothing else escapes.



CONSTANTS FROM config/constants.py

None.



CLASS: MeterMindError

FUNCTION SIGNATURE

class MeterMindError(Exception)
PURPOSE

The parent every error in the platform inherits from.

REQUIREMENTS

Inherits from the built-in exception type and adds nothing to it.
Catching this one catches every error the platform raises deliberately. Nothing in the platform raises a bare built-in exception where one of these would do.
RETURNS

Not applicable.



CLASS: UnsupportedCategoryError

FUNCTION SIGNATURE

class UnsupportedCategoryError(MeterMindError)
PURPOSE

Raised where a consumer category has no published schedule.

REQUIREMENTS

Inherits from MeterMindError and adds nothing to it.
RETURNS

Not applicable.



CLASS: ReadingStorageError

FUNCTION SIGNATURE

class ReadingStorageError(MeterMindError)
PURPOSE

Raised where a reading cannot be written or cannot be found.

REQUIREMENTS

Inherits from MeterMindError and adds nothing to it.
Both stores of Week 3 Day 1 and the service routes of Week 2 Day 4 raise it.
RETURNS

Not applicable.



CLASS: InvalidReadingError

FUNCTION SIGNATURE

class InvalidReadingError(MeterMindError)
PURPOSE

Raised where a reading cannot be true.

REQUIREMENTS

Inherits from MeterMindError and adds nothing to it.
RETURNS

Not applicable.





MODULE: metermind/core/tariff_calculations.py

The pricing of Week 1 Day 2, moved into the package and reading its figures from config/constants.py rather than declaring them. Three functions today; the proration pair arrives on Week 1 Day 5 and the whole module is what Week 2, Week 5 Day 1 and the assistant tool of Week 7 Day 4 price with.



CONSTANTS FROM config/constants.py

METER_ROLLOVER_UNITS - Integer. The reading at which a meter rolls past its last digit and starts again.

SLAB_TABLE_INR_BY_CATEGORY - Dictionary. The block table for each consumer category, each block a pair of an upper limit in units and a rate in rupees a unit.

FIXED_CHARGE_INR_PER_KW_BY_CATEGORY - Dictionary. The fixed charge for each kilowatt sanctioned, for the categories billed by kilowatt.

FIXED_CHARGE_INR_PER_HORSEPOWER - Float. The fixed charge for each horsepower.

HORSEPOWER_PER_KILOWATT - Float. The conversion between the two.

ELECTRICITY_DUTY_PERCENT_BY_CATEGORY - Dictionary. The duty each category carries.

SUBSIDY_INR_PER_UNIT_BY_CATEGORY - Dictionary. The rebate each category earns for each unit used, where it qualifies.

SUBSIDY_QUALIFYING_UNITS_BY_CATEGORY - Dictionary. The consumption at or under which each category qualifies.

PUBLISHED NAME: TELESCOPIC_CATEGORIES

TELESCOPIC_CATEGORIES - Tuple. The categories charged block by block, declared at the top of this module. A category not named here is charged the other way.



FUNCTION: calculate_units_consumed

FUNCTION SIGNATURE

calculate_units_consumed(previous_reading, current_reading, physical_maximum_units)
PARAMETERS

previous_reading - Float. What the meter showed at the start of the cycle.

current_reading - Float. What the meter shows now.

physical_maximum_units - Float. The most this connection could physically have drawn across the cycle, worked out by the caller.

PURPOSE

Returns the units the cycle used, reading a meter that has rolled past its last digit as a rollover rather than as a mistake.

REQUIREMENTS

Behaves as units_consumed of Week 1 Day 2 behaved, with the meter ceiling read from METER_ROLLOVER_UNITS rather than declared in the file.
RETURNS

A float, the units consumed.



FUNCTION: calculate_slab_energy_charge

FUNCTION SIGNATURE

calculate_slab_energy_charge(consumer_category, units, blocks=None)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

units - Float. The units the cycle used.

blocks - Tuple of pairs, optional. A block table to charge against instead of the published one. Where it is not supplied, the category's published table is used. Week 1 Day 5 supplies it with a prorated table.

PURPOSE

Returns the energy charge for a cycle, under whichever of the two block conventions the category is billed by.

REQUIREMENTS

A category with no published schedule raises UnsupportedCategoryError naming the category. It does not return zero and it does not fall back to another category's table.
A TELESCOPIC category is charged block by block; a NON-TELESCOPIC category is charged at the single rate of the block its whole consumption lands in. Which convention applies is decided by TELESCOPIC_CATEGORIES.
Where a block table is supplied, it is charged against in place of the published one, under the same convention the category is billed by.
RETURNS

A float, the energy charge in rupees.



FUNCTION: calculate_bill_amount

FUNCTION SIGNATURE

calculate_bill_amount(consumer_category, units, sanctioned_load_kw)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

units - Float. The units the cycle used.

sanctioned_load_kw - Float. The load the connection is sanctioned for, in kilowatts.

PURPOSE

Returns what the cycle costs: the energy charge, the fixed charge and the duty, less the rebate.

REQUIREMENTS

The energy charge comes from calculate_slab_energy_charge, never from arithmetic repeated here.
The fixed charge follows the sanctioned load, by horsepower for the agricultural category and by kilowatt for the others.
The duty is the category's published percentage of the energy charge alone.
The rebate is means-tested by consumption exactly as on Week 1 Day 2: the whole consumption earns it at or under the qualifying figure, and nothing earns it above.
A bill is never negative.
This is the one function the rest of the platform prices with. Week 2 Day 4, Week 5 Day 1 and the calculate_bill tool of Week 7 Day 4 all answer with what it returns.
RETURNS

A float, the amount in rupees.





MODULE: metermind/data_access/file_storage.py

The reading book on disk. One class today, gaining a third method on Week 1 Day 5.

CONSTANTS FROM config/constants.py

None.

CLASS: ReadingFileStorage

Reads and writes the reading book as CSV under one directory. Four members by the end of the week: a constructor and two methods today, and a third method on Week 1 Day 5.



CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, directory)
PARAMETERS

directory - Text or path. The folder this storage reads from and writes to.

PURPOSE

Holds the folder every later call is resolved against.

REQUIREMENTS

The folder is held as a path object, so a caller may supply either a string or a path.
The folder is not created here. A storage that has only ever been read from must not leave an empty folder behind.
RETURNS

Nothing. A constructor.



METHOD: save_readings_csv

FUNCTION SIGNATURE

save_readings_csv(self, file_name, readings)
PARAMETERS

file_name - Text. The file to write, inside this storage's folder.

readings - List of dictionaries. The readings to write, each keyed by column name.

PURPOSE

Writes readings to a CSV file with a header row, and reports where it wrote them.

REQUIREMENTS

An empty list raises ReadingStorageError. A file with a header and no rows is not what the caller asked for.
The folder is created if it is not there.
The header is the column names of the first reading, in the order that reading carries them.
Returns the path written, so a caller need not rebuild it.
RETURNS

A path, the file written.



METHOD: load_readings_csv

FUNCTION SIGNATURE

load_readings_csv(self, file_name)
PARAMETERS

file_name - Text. The file to read, inside this storage's folder.

PURPOSE

Reads a reading book back from CSV.

REQUIREMENTS

A file that is not there raises ReadingStorageError naming the path looked for.
Every reading comes back as a dictionary keyed by the header row. Every value comes back as text, because that is what a CSV holds; converting them is the caller's business.
RETURNS

A list of dictionaries, one per row.



INPUT AND OUTPUT

INPUT

None. Nothing written today reads a file of its own accord.



RUN COMMAND

None. The three modules of this day carry no demonstration, and none of them is run directly. metermind/data_access/file_storage.py gets one on Week 1 Day 5, once the loader that reads the register is written, and metermind/core/tariff_calculations.py gets one on Week 2 Day 1, once proration completes it. What this day produces is checked by its testcases.



CONSOLE OUTPUT

None.



GENERATED FILES

None. This day writes only where a caller asks it to.



=============== WEEK 1 DAY 4 TASK ===============



The class of Week 1 Day 2 becomes a hierarchy. One base class holds everything common to a connection, two subclasses override only what their category bills differently, and a factory returns the right one from a record.



MODULE: metermind/core/entities.py

Three classes and one factory. Nothing outside this module decides which class to build; callers hand a record to the factory and are given a connection that already knows how it is billed.



CONSTANTS FROM config/constants.py

CONSUMER_CATEGORIES - Tuple. The three categories the company bills.

HOURS_IN_A_DAY, CAPACITY_ALLOWANCE_FACTOR - Integer and float. What a connection could physically draw across a cycle is derived from these two together with the sanctioned load and the cycle length.

SLAB_TABLE_INR_BY_CATEGORY, FIXED_CHARGE_INR_PER_KW_BY_CATEGORY, FIXED_CHARGE_INR_PER_HORSEPOWER, HORSEPOWER_PER_KILOWATT, ELECTRICITY_DUTY_PERCENT_BY_CATEGORY, SUBSIDY_INR_PER_UNIT_BY_CATEGORY, SUBSIDY_QUALIFYING_UNITS_BY_CATEGORY - As on Week 1 Day 3.

MINIMUM_CYCLE_DAYS, MAXIMUM_CYCLE_DAYS - Integers. The shortest and longest a billing cycle may run.



CLASS: ServiceConnection

One connection, held as an object, able to price itself and to state why it would be refused. This is the domestic connection and it is also the base every other category inherits from. Nine members in all: a constructor and eight methods.



CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, account_number, consumer_category, sanctioned_load_kw, cycle_days,
         previous_reading, current_reading)
PARAMETERS

account_number - Text. The connection billed.

consumer_category - Text. domestic, commercial or agricultural.

sanctioned_load_kw - Float. The load the connection is sanctioned for, in kilowatts.

cycle_days - Integer. Days in the billing cycle.

previous_reading, current_reading - Float. What the meter showed at each end of the cycle.

PURPOSE

Holds one connection and settles, once, the two derived figures every method afterwards depends on.

REQUIREMENTS

A category that is not one of CONSUMER_CATEGORIES raises UnsupportedCategoryError naming the category. An object that cannot be billed must not be built at all.
The six values are held as attributes under the names they were given.
physical_maximum_units is derived here and held as an attribute, from the sanctioned load, the hours in a day, the cycle length and the capacity allowance. Both the rollover reading and one of the refusals depend on it, so it is settled once rather than recomputed.
units_consumed is derived here and held as an attribute, by calling calculate_units_consumed of Week 1 Day 3. The arithmetic is not repeated in this module.
RETURNS

Nothing. A constructor.



METHOD: applicable_slab_table

FUNCTION SIGNATURE

applicable_slab_table(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the block table this connection's category is billed against.

REQUIREMENTS

The table is read from SLAB_TABLE_INR_BY_CATEGORY by the category this connection holds.
Every method that needs the table asks this one for it, so a subclass that must be billed against a different table overrides one method rather than several.
RETURNS

A tuple of pairs, each an upper limit in units and a rate in rupees a unit.



METHOD: energy_charge_inr

FUNCTION SIGNATURE

energy_charge_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the energy charge for this connection's consumption.

REQUIREMENTS

The base class charges TELESCOPICALLY: only the units falling inside a block are charged at that block's rate, and every block below is charged at its own.
The table charged against is whatever applicable_slab_table returns.
RETURNS

A float, the energy charge in rupees.



METHOD: fixed_charge_inr

FUNCTION SIGNATURE

fixed_charge_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the fixed charge this connection carries.

REQUIREMENTS

The base class bills for each kilowatt sanctioned, at the category's published rate.
The charge follows the sanctioned load and not the consumption, so a connection that used nothing still carries it.
RETURNS

A float, the fixed charge in rupees.



METHOD: electricity_duty_inr

FUNCTION SIGNATURE

electricity_duty_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the electricity duty this connection carries.

REQUIREMENTS

The duty is the category's published percentage of the energy charge alone, and the energy charge is obtained by calling energy_charge_inr rather than by repeating it. A subclass that changes how energy is charged therefore changes the duty without touching this method.
RETURNS

A float, the duty in rupees.



METHOD: subsidy_inr

FUNCTION SIGNATURE

subsidy_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the rebate this connection earns.

REQUIREMENTS

The base class means-tests the rebate by consumption: the whole consumption earns it at or under the category's qualifying figure, and nothing earns it above.
RETURNS

A float, the rebate in rupees.



METHOD: net_bill_inr

FUNCTION SIGNATURE

net_bill_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns what this connection's cycle costs.

REQUIREMENTS

The four components are obtained by calling the four methods above, so every subclass override reaches this method without being copied into it.
A bill is never negative. The agricultural rebate exceeds the agricultural tariff, so a small agricultural cycle reaches zero and stops there.
RETURNS

A float, the amount in rupees.



METHOD: refusal_reasons

FUNCTION SIGNATURE

refusal_reasons(self)
PARAMETERS

None beyond self.

PURPOSE

Returns every reason this reading would be refused, and an empty list where there is none.

REQUIREMENTS

Three rules are checked, and all three are checked every time. A reading breaking two rules reports two reasons, not the first one found.
A meter that went backwards with no rollover explaining it is one reason.
Consumption above what the sanctioned load could physically draw is a second.
A billing cycle shorter or longer than a cycle may run is a third.
Each reason is a sentence that can be read on its own, without the reading beside it. These are the sentences the service returns to a caller on Week 2 Day 4. The cleaning pipeline of Week 2 Day 1 publishes its own set in REJECTION_REASONS: it judges a raw book row rather than a built connection, so it can refuse for things a connection could never be built from at all, and its wording is its own.
RETURNS

A list of text, empty where nothing is broken.



METHOD: is_billable

FUNCTION SIGNATURE

is_billable(self)
PARAMETERS

None beyond self.

PURPOSE

States whether this reading may be billed.

REQUIREMENTS

A reading is billable exactly when refusal_reasons is empty. The two must never disagree, so this method is derived from that one rather than repeating its checks.
RETURNS

A boolean.



CLASS: CommercialConnection

FUNCTION SIGNATURE

class CommercialConnection(ServiceConnection)
PURPOSE

A commercial connection, which differs from the base in one respect only.

REQUIREMENTS

Inherits everything from ServiceConnection and overrides energy_charge_inr alone.


METHOD: energy_charge_inr

FUNCTION SIGNATURE

energy_charge_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the energy charge under the NON-TELESCOPIC convention this category is billed by.

REQUIREMENTS

The whole consumption is charged at the single rate of the block it lands in, not block by block. One unit past a block boundary reprices the entire cycle.
The table charged against is whatever applicable_slab_table returns.
RETURNS

A float, the energy charge in rupees.



CLASS: AgriculturalConnection

FUNCTION SIGNATURE

class AgriculturalConnection(ServiceConnection)
PURPOSE

An agricultural connection, which differs from the base in two respects.

REQUIREMENTS

Inherits everything from ServiceConnection and overrides fixed_charge_inr and subsidy_inr.


METHOD: fixed_charge_inr

FUNCTION SIGNATURE

fixed_charge_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the fixed charge, which this category is billed for by horsepower rather than by kilowatt.

REQUIREMENTS

The sanctioned load is converted to horsepower and charged at the published rate for each one.
RETURNS

A float, the fixed charge in rupees.



METHOD: subsidy_inr

FUNCTION SIGNATURE

subsidy_inr(self)
PARAMETERS

None beyond self.

PURPOSE

Returns the rebate, which this category earns on every unit whatever it used.

REQUIREMENTS

There is no qualifying consumption to test against for this category. Every unit earns the rebate.
RETURNS

A float, the rebate in rupees.



FUNCTION: create_service_connection

FUNCTION SIGNATURE

create_service_connection(record)
PARAMETERS

record - Dictionary. One reading, keyed by the column names of the reading book: account_number, consumer_category, sanctioned_load_kw, cycle_days, previous_reading and current_reading.

PURPOSE

Returns a connection of the class the record's category calls for, already built.

REQUIREMENTS

The category is settled to lower case with surrounding whitespace removed before it is read, because the book carries it spelled several ways.
Each of the three categories maps to its own class. A category outside the three raises UnsupportedCategoryError naming it.
The account number is settled to upper case with surrounding whitespace removed.
Every numeric field is converted to its type whatever the record supplied it as, because a record read back from CSV supplies every field as text.
No caller outside this module names a connection class. This function is how one is obtained.
RETURNS

A ServiceConnection, a CommercialConnection or an AgriculturalConnection.



MAIN BLOCK

Prices the same cycle under all three categories and prints one line each, then states why the agricultural bill is nil.



INPUT AND OUTPUT

INPUT

None. The demonstration builds its own record.



RUN COMMAND

python3 -m metermind.core.entities


CONSOLE OUTPUT

domestic      467 units on a 3 kW connection -> Rs. 2854.48
commercial    467 units on a 3 kW connection -> Rs. 4812.66
agricultural  467 units on a 3 kW connection -> Rs. 0.0
an agricultural cycle costs nothing because the rebate of Rs. 2.6 a unit is larger than the tariff of Rs. 2.25 a unit, and a bill is never negative
The fourth line is printed as one line and is shown as one line above. It says why the agricultural bill is nil rather than negative: the rebate for each unit exceeds the tariff for each unit, and a bill floors at zero.



GENERATED FILES

None.



=============== WEEK 1 DAY 5 TASK ===============

Three modules gain work today: two wrappers that guard a call and time it, the identifier checks the whole platform validates with, the proration a mid-cycle tariff change forces, and a loader that turns rows into connection objects.



MODULE: metermind/core/decorators.py

Two decorators. Neither changes what the function it wraps returns.



CONSTANTS FROM config/constants.py

None.



FUNCTION: reject_negative_readings

FUNCTION SIGNATURE

reject_negative_readings(wrapped_function)
PARAMETERS

wrapped_function - Callable. The function being wrapped.

PURPOSE

Returns a wrapper that refuses a call carrying a negative number before the wrapped function runs.

REQUIREMENTS

Every argument is examined, whether it was passed by position or by name.
A negative number raises InvalidReadingError naming the wrapped function and the value. The wrapped function is not called at all.
A boolean is not a number for this purpose, even though the language counts it as one. A call carrying False must not be refused.
The wrapper carries the wrapped function's name and documentation forward, so the platform still reports the right name in an error.
A call carrying nothing negative returns exactly what the wrapped function returned.
RETURNS

A callable, the wrapper.



FUNCTION: measure_execution_duration

FUNCTION SIGNATURE

measure_execution_duration(wrapped_function)
PARAMETERS

wrapped_function - Callable. The function being wrapped.

PURPOSE

Returns a wrapper that records how long the wrapped function took without changing what it returned.

REQUIREMENTS

The elapsed time of the most recent call is published on the wrapper itself as last_duration_seconds, so a caller reads it from the wrapper rather than from the return value.
last_duration_seconds exists and is zero before the wrapper has ever been called, so reading it is never an error.
The wrapper returns exactly what the wrapped function returned. It must not return the duration, and it must not return a pair.
The wrapper carries the wrapped function's name and documentation forward.
RETURNS

A callable, the wrapper.



MAIN BLOCK

Wraps a small function, calls it, and prints both what it returned and what the wrapper timed.





MODULE: metermind/core/validators.py

Four checks, each answering a plain yes or no. The service of Weeks 2 and 3, the cleaning of Week 2 Day 1 and the reference extraction of Week 6 Day 3 all validate through these.



CONSTANTS FROM config/constants.py

ACCOUNT_NUMBER_PATTERN - Text. The published shape of an account number.

METER_SERIAL_PATTERN - Text. The published shape of a meter serial.

BILLING_PERIOD_PATTERN - Text. The published shape of a billing period.

EMAIL_ADDRESS_PATTERN - Text. The published shape of an email address.



FUNCTION: validate_account_number

FUNCTION SIGNATURE

validate_account_number(account_number)
PARAMETERS

account_number - Any. What is to be checked.

PURPOSE

States whether the value is a well-formed account number.

REQUIREMENTS

The value must match the whole of the published pattern, not merely contain something matching it. An account number with anything before or after it is not well formed.
Surrounding whitespace is disregarded before the check.
A value that is not text returns False rather than raising. Every one of these four checks answers rather than fails.
RETURNS

A boolean.



FUNCTION: validate_meter_serial

FUNCTION SIGNATURE

validate_meter_serial(meter_serial)
PARAMETERS

meter_serial - Any. What is to be checked.

PURPOSE

States whether the value is a well-formed meter serial.

REQUIREMENTS

As validate_account_number, against METER_SERIAL_PATTERN.
RETURNS

A boolean.



FUNCTION: validate_billing_period

FUNCTION SIGNATURE

validate_billing_period(billing_period)
PARAMETERS

billing_period - Any. What is to be checked.

PURPOSE

States whether the value is a well-formed billing period.

REQUIREMENTS

As validate_account_number, against BILLING_PERIOD_PATTERN. A month outside the twelve is not well formed.
RETURNS

A boolean.



FUNCTION: validate_email_address

FUNCTION SIGNATURE

validate_email_address(email_address)
PARAMETERS

email_address - Any. What is to be checked.

PURPOSE

States whether the value is an address a reply could be sent to.

REQUIREMENTS

As validate_account_number, against EMAIL_ADDRESS_PATTERN, with the value settled to lower case before the check.
RETURNS

A boolean.



MAIN BLOCK

Prints one line for a well-formed and a malformed account number, and the same for a billing period.





MODULE: metermind/core/tariff_calculations.py

Gains two functions today. A tariff order may be replaced part way through a billing cycle, and a cycle spanning two orders is billed against both. Week 2 Day 1 adds a third, which prices a whole book at once.



CONSTANTS FROM config/constants.py

UNLIMITED_UNITS - Integer. The upper limit written against a block that has none.

CONSUMER_CATEGORIES - Tuple. The three categories the company bills.

Those already named on Week 1 Day 3 remain in use.



FUNCTION: calculate_prorated_slab_limits

FUNCTION SIGNATURE

calculate_prorated_slab_limits(blocks, day_share)
PARAMETERS

blocks - Tuple of pairs. A published block table, each block an upper limit in units and a rate in rupees a unit.

day_share - Float. The share of the cycle this table governs, between zero and one.

PURPOSE

Returns the same block table with its limits scaled to the share of the cycle it governs.

REQUIREMENTS

Every block limit is scaled by the share. A block allowing a hundred units over a whole cycle allows fewer over part of one, or a cycle split in two would receive its allowance twice.
The rates are never scaled. A rate is a rate whatever part of the cycle it applies to.
The block that has no upper limit keeps the limit standing for that, unscaled. Scaling a stand-in for infinity produces a smaller stand-in for infinity, which is a different table.
RETURNS

A tuple of pairs, in the order supplied.



FUNCTION: calculate_prorated_energy_charge

FUNCTION SIGNATURE

calculate_prorated_energy_charge(consumer_category, units, cycle_days,
                                 days_on_the_earlier_order, earlier_blocks, later_blocks)
PARAMETERS

consumer_category - Text. domestic, commercial or agricultural.

units - Float. The units the whole cycle used.

cycle_days - Integer. Days in the whole billing cycle.

days_on_the_earlier_order - Integer. How many of those days fell under the earlier order.

earlier_blocks, later_blocks - Tuple of pairs. The block tables of the two orders.

PURPOSE

Returns the energy charge for a cycle that spans a change of tariff order.

REQUIREMENTS

The cycle is split by days, and the consumption is apportioned to each part in the same proportion.
Each part is charged against its own order's table, with that table's limits scaled to that part's share by calculate_prorated_slab_limits.
The two parts are added.
A cycle whose two orders carry the same table must come out at exactly what the whole cycle would have cost on that table alone. This is what makes the proration correct rather than merely plausible.
RETURNS

A float, the energy charge in rupees.



MODULE: metermind/data_access/file_storage.py

Gains its third method today.

METHOD: load_connection_objects

FUNCTION SIGNATURE

load_connection_objects(self, file_name)
PARAMETERS

file_name - Text. The file to read, inside this storage's folder.

PURPOSE

Reads a reading book and returns it as connection objects rather than as dictionaries.

REQUIREMENTS

The rows are obtained by calling load_readings_csv, and each is turned into a connection by create_service_connection of Week 1 Day 4. Neither is reimplemented here.
A row the factory will not accept - an unsupported category, a missing column, a figure that will not convert - is passed over and the rest of the book is still returned. One bad row in a file of five thousand must not cost the caller the other four thousand nine hundred and ninety-nine.
The order of the file is kept.
RETURNS

A list of connection objects.



MAIN BLOCK

Loads data/reading_book_predict.csv through this method and prints how many connections were built from it.



INPUT AND OUTPUT

INPUT

data/reading_book_predict.csv - Read by the demonstration of metermind/data_access/file_storage.py.



RUN COMMAND

python3 -m metermind.core.validators
python3 -m metermind.core.decorators
python3 -m metermind.data_access.file_storage


CONSOLE OUTPUT

account number ACC10000123    well formed: True
account number ACC1           well formed: False
billing period 2026-06        well formed: True
billing period 2026-13        well formed: False
add_up([1, 2, 3]) returned 6 and the wrapper timed it at 0.000001 seconds
connections loaded: 5000


GENERATED FILES

None.



WEEK 2



=============== WEEK 2 DAY 1 TASK ==============



The whole book is priced in one pass rather than a row at a time, and made fit to be priced first: every row that cannot be true is refused, and the reason it was refused is recorded beside it.



MODULE: metermind/core/tariff_calculations.py

Gains its last function today: the one that prices a whole reading book at once.



CONSTANTS FROM config/constants.py

CONSUMER_CATEGORIES - Tuple. The three categories the company bills. Those already named on Week 1 Day 3 remain in use.



FUNCTION: calculate_bill_amounts

FUNCTION SIGNATURE

calculate_bill_amounts(book)
PARAMETERS

book - DataFrame. A reading book carrying at least units_consumed, sanctioned_load_kw and consumer_category.

PURPOSE

Prices a whole reading book at once and returns the four charges and the net amount as columns.

REQUIREMENTS

The whole book is priced without looping over its rows. Thirty thousand rows priced one at a time is the wrong tool for the job, and Week 2 Day 1 prices the whole book with this.
Each category is priced under its own convention, telescopic or otherwise, and its own fixed charge basis, kilowatt or horsepower.
The rebate is means-tested by consumption for each category as elsewhere in the platform.
The net amount is the energy charge plus the fixed charge plus the duty, less the rebate, and never below zero.
A row must come out at the same figure this book would have produced one reading at a time through calculate_bill_amount. Two prices for one reading is a platform that cannot be trusted.
RETURNS

A Series named net_bill_inr, the net amount in rupees, one value per reading in the order supplied and carrying the same index the book was handed with.





MODULE: metermind/data_access/cleaning_pipeline.py

Three published sequences and three functions. Everything the models of Weeks 3 to 5 are fitted on comes out of here, so a row this module keeps is a row those weeks trust.



CONSTANTS FROM config/constants.py

CONSUMER_CATEGORIES - Tuple. The three categories the company bills. A row outside them is refused.

MINIMUM_CYCLE_DAYS, MAXIMUM_CYCLE_DAYS - Integers. The permitted length of a billing cycle.

HOURS_IN_A_DAY - Integer.

IMPLAUSIBLE_CAPACITY_FACTOR - Float. The multiple of the sanctioned load above which a consumption is not merely suspicious but impossible. This is a different question from the capacity allowance of Week 1 Day 4: a reading a little above the sanctioned load is flagged for somebody to look at, and a reading far above it is refused outright.

METER_ROLLOVER_UNITS - Integer. The reading at which a meter rolls past its last digit.

READING_BOOK_TRAIN_PATH, CLEAN_READING_BOOK_PATH, REJECTED_READING_BOOK_PATH - Text. The book read and the two files written.

PUBLISHED NAME: REJECTION_REASONS

REJECTION_REASONS - Tuple of text. The eight reasons a row may be refused, in the order they are tested: a required field is empty, the read date could not be read, the billing period is not a year and a month, the consumer category has no tariff schedule, the sanctioned load is not above zero, the billing cycle length is outside the permitted range, the current reading is below the previous reading, and the consumption could not be drawn by any load on file. Each is a sentence that can be read on its own. A row is never refused for a reason outside this tuple, and the reason written beside a refused row is one of these exactly as published.

PUBLISHED NAME: REQUIRED_FIELDS

REQUIRED_FIELDS - Tuple of text. The nine columns a row must carry a value in before any other rule is applied.

PUBLISHED NAME: READ_DATE_FORMATS

READ_DATE_FORMATS - Tuple of text. The four date shapes the raw book carries, tried in this order: %Y-%m-%d, %d/%m/%Y, %d-%b-%Y and %d.%m.%Y.



FUNCTION: parse_read_dates

FUNCTION SIGNATURE

parse_read_dates(book)
PARAMETERS

book - DataFrame. The raw reading book, carrying a read_date column.

PURPOSE

Returns the read date of every row as a real date, whichever of the four shapes it was written in.

REQUIREMENTS

All four published shapes are read. A row is attempted against each shape in turn until one succeeds, and rows already read are not attempted again.
A row whose date matches none of the four comes back empty rather than raising. The book carries rows with no date at all and rows with text where a date should be, and both are the cleaner's business rather than this function's.
The result carries one entry per row of the book, in the order supplied, and keeps the book's own row labels so it can be set beside it.
RETURNS

A Series of dates, one per row, empty where the date could not be read.



FUNCTION: first_broken_rule

FUNCTION SIGNATURE

first_broken_rule(row)
PARAMETERS

row - Series. One row of the reading book, carrying the parsed read date in a column named read_on alongside its own columns.

PURPOSE

Returns the first published reason this row is refused, and an empty string where it is refused for none.

REQUIREMENTS

The rules are applied IN THE PUBLISHED ORDER, and the first one broken is the answer. A row breaking three rules is reported against one, so that the rejection file counts each row once and the counts across reasons add back to the rows refused.
A row missing a value in any of REQUIRED_FIELDS is refused before any other rule is tried, because the later rules would be reading a value that is not there.
The remaining rules test, in order: a read date that could not be read, a billing period that is not a year and a month, a consumer category with no tariff schedule, a sanctioned load that is not above zero, a cycle length outside the permitted range, a meter that went backwards without a rollover explaining it, and a consumption no load on file could have drawn. The last two rest on the same figure: the units this connection could have drawn across this cycle at IMPLAUSIBLE_CAPACITY_FACTOR times its sanctioned load. A backwards meter is explained by a rollover only where that figure would have carried it past METER_ROLLOVER_UNITS.
Every reason returned is a member of REJECTION_REASONS, returned unaltered.
RETURNS

Text, one of REJECTION_REASONS, or an empty string.



FUNCTION: clean_reading_book

FUNCTION SIGNATURE

clean_reading_book(book_path, clean_path, rejected_path)
PARAMETERS

book_path - Text or path. The raw reading book to clean.

clean_path - Text or path. Where the rows that survive are written.

rejected_path - Text or path. Where the rows that are refused are written, each carrying the reason.

PURPOSE

Cleans a whole reading book, writes both outcomes, and reports how many went each way.

REQUIREMENTS

Every numeric column is converted before any rule is tested, and a value that will not convert becomes empty rather than raising. The raw book carries text in numeric columns.
The read date is parsed through parse_read_dates and each row is judged by first_broken_rule. Neither is reimplemented here.
NO ROW IS LOST. The rows written to the two files add back exactly to the rows read. A cleaner that silently drops a row is worse than one that refuses it loudly.
The rejected file carries the reason against each row in a column named rejection_reason; the clean file does not carry that column at all.
Both parent folders are created if they are not there.
RETURNS

A dictionary of two counts, keyed kept and rejected.



MAIN BLOCK

Cleans data/reading_book_train.csv into the two files below and prints the two counts.



INPUT AND OUTPUT

INPUT

data/reading_book_train.csv - The raw reading book, 30,000 rows.



RUN COMMAND

python3 -m metermind.core.tariff_calculations
python3 -m metermind.data_access.cleaning_pipeline


CONSOLE OUTPUT

units consumed: 467.0
energy charge : 2575.7
current demand: 2854.48
a cycle split 14 days on the old order and 16 on the new: 2675.33

kept: 28021 rejected: 1979


GENERATED FILES

processed_data/readings_clean.csv - The 28,021 rows that survive. Every model day from Week 3 Day 5 onwards is fitted on this file.

processed_data/readings_rejected.csv - The 1,979 rows refused, each carrying the published reason it was refused for.



=============== WEEK 2 DAY 2 TASK ================



The clean book moves off the file system and into a database, and the billing office gets the three grouped reports it reads.



MODULE: metermind/data_access/database_loader.py

One published name and one class of four members. The table this module builds is what the reporting of Week 2 Day 2, the look_up_reading tool of Week 7 Day 4 and the assistant of Week 8 all read.



CONSTANTS FROM config/constants.py

CLEAN_READING_BOOK_PATH - Text. The clean book the demonstration loads.

READINGS_DATABASE_PATH - Text. The database file written.

PUBLISHED NAME: READINGS_TABLE

READINGS_TABLE - Text. The name of the table this module owns. Every statement in the module names the table through this rather than spelling it.



CLASS: ReadingDatabase

A connection to one SQLite file, holding the reading book. Four members: a constructor and three methods.



CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, database_path)
PARAMETERS

database_path - Text or path. The database file to open, created if it is not there.

PURPOSE

Opens the database and settles how rows come back from it.

REQUIREMENTS

The path is held as text, so a caller may supply either a string or a path.
The open connection is held as an attribute named connection, because the reporting module of this day runs its own statements against it.
Rows are returned in a form that can be read by column name, not only by position. Every method below hands back dictionaries, and a caller reading a report by position would break the first time a column moved.
RETURNS

Nothing. A constructor.



METHOD: create_readings_table

FUNCTION SIGNATURE

create_readings_table(self, book)
PARAMETERS

book - DataFrame. The clean reading book to load.

PURPOSE

Builds the readings table from the book's own columns and loads every row into it.

REQUIREMENTS

The table is built from the columns the book carries rather than from a column list written into this module. A book that gains a column must not need this module edited.
reading_id is the primary key, so the same reading cannot be stored twice.
Any table left from an earlier load is dropped first. Loading twice must leave the same table it would have left once, not two copies of every row.
Every row is loaded, and the load is committed before the method returns.
Returns how many rows were loaded, so a caller need not count them again.
RETURNS

An integer, the rows loaded.



METHOD: find_reading_by_identifier

FUNCTION SIGNATURE

find_reading_by_identifier(self, reading_identifier)
PARAMETERS

reading_identifier - Text. The reading to find.

PURPOSE

Returns one reading by its identifier.

REQUIREMENTS

An identifier nothing is stored against returns nothing rather than raising. Not finding something is an answer, and the caller decides what to do about it. The look_up_reading tool of Week 7 Day 4 is the caller that turns it into an error.
The reading comes back keyed by column name.
The identifier is bound as a parameter of the statement and never assembled into its text.
RETURNS

A dictionary, or nothing where the identifier is not stored.



METHOD: delete_reading_by_identifier

FUNCTION SIGNATURE

delete_reading_by_identifier(self, reading_identifier)
PARAMETERS

reading_identifier - Text. The reading to remove.

PURPOSE

Removes one reading and reports that it removed it.

REQUIREMENTS

An identifier nothing is stored against raises ReadingStorageError naming it. Here, unlike finding, silence would be wrong: a caller asking for a removal is entitled to know it did not happen.
The removal is committed before the method returns.
Returns how many rows were removed, which is one.
RETURNS

An integer.



MAIN BLOCK

Loads processed_data/readings_clean.csv into the database and prints how many rows were stored.





MODULE: metermind/data_access/database_reports.py

Three published queries, three functions that run them and one that writes them out. The queries are written in SQL and do their grouping in the database rather than in Python.



CONSTANTS FROM config/constants.py

READINGS_DATABASE_PATH - Text. The database read.

READING_REPORTS_PATH - Text. The report file written.



PUBLISHED NAMES: EXCEPTION_RATE_QUERY, ESTIMATED_READ_QUERY, BILLED_UNITS_QUERY

Three text constants, each one SQL statement. Each groups the readings table one way, counts what the office asks for, and orders the result so the row that matters most is first. Each is declared once at the top of the module and named by the function that runs it.



FUNCTION: exception_rate_by_category

FUNCTION SIGNATURE

exception_rate_by_category(database)
PARAMETERS

database - A ReadingDatabase. The database to query.

PURPOSE

Returns, for each consumer category, how many cycles were flagged and what share of them need somebody to go and look.

REQUIREMENTS

The grouping and the counting are done by the database, through EXCEPTION_RATE_QUERY. This function runs the statement and returns the rows; it does not group anything itself.
Every row comes back keyed by column name.
One row per consumer category present, and no category appears twice.
RETURNS

A list of dictionaries.



FUNCTION: estimated_read_share_by_month

FUNCTION SIGNATURE

estimated_read_share_by_month(database)
PARAMETERS

database - A ReadingDatabase. The database to query.

PURPOSE

Returns, for each billing period, how many cycles were flagged and what share of them were billed without a meter reader seeing the meter.

REQUIREMENTS

As exception_rate_by_category, through ESTIMATED_READ_QUERY, grouped by billing period and ordered by it.
RETURNS

A list of dictionaries.



FUNCTION: billed_units_by_division

FUNCTION SIGNATURE

billed_units_by_division(database)
PARAMETERS

database - A ReadingDatabase. The database to query.

PURPOSE

Returns, for each division, how many cycles were flagged and the units billed across them.

REQUIREMENTS

As exception_rate_by_category, through BILLED_UNITS_QUERY, grouped by division.
The units column is stored as text and must be read as a number before it is summed or averaged, or the totals will be wrong rather than merely ugly.
RETURNS

A list of dictionaries.



FUNCTION: write_report_files

FUNCTION SIGNATURE

write_report_files(database, report_path)
PARAMETERS

database - A ReadingDatabase. The database to query.

report_path - Text or path. The file to write.

PURPOSE

Runs all three reports and writes them into one file the office can open.

REQUIREMENTS

All three reports are obtained by calling the three functions above.
Each report is written under a heading in capitals, followed by its column names, followed by its rows, followed by a blank line separating it from the next.
The parent folder is created if it is not there.
Returns the path written.
RETURNS

A path, the file written.



MAIN BLOCK

Writes all three reports to output/reading_reports.csv and prints where it wrote them.



INPUT AND OUTPUT

INPUT

processed_data/readings_clean.csv - Written by Week 2 Day 1. This day cannot run before it.



RUN COMMAND

python3 -m metermind.data_access.database_loader
python3 -m metermind.data_access.database_reports


CONSOLE OUTPUT

stored: 28021
written: output/reading_reports.csv


GENERATED FILES

database/metermind.sqlite - The reading book as a database table. Read again by Week 7 Day 4 and by the assistant of Week 8.

output/reading_reports.csv - The three grouped reports, one under another.



=============== WEEK 2 DAY 3 TASK ===============

The domain becomes a service. One health route today, and a request model that refuses a malformed body before any handler sees it.



MODULE: metermind/api/init.py

Package marker. Empty.



MODULE: metermind/api/routers/init.py

Package marker. Empty.



MODULE: metermind/api/schemas.py

The models every route validates against. Two today; the module grows on Week 2 Day 4, Week 3 Days 2 to 4 and Week 5 Day 1.



CONSTANTS FROM config/constants.py

MINIMUM_CYCLE_DAYS, MAXIMUM_CYCLE_DAYS - Integers. The permitted length of a billing cycle, enforced at the door rather than inside a handler.

METER_ROLLOVER_UNITS - Integer. A meter reading is below this by definition.



CLASS: HealthReply

FUNCTION SIGNATURE

class HealthReply(BaseModel)
FIELDS

service - Text. The service answering.

status - Text. Whether it is up.

PURPOSE

The shape of the health route's reply.

REQUIREMENTS

Both fields are required. The route declares this model as its response model, so a reply missing either is an error in the service rather than something a caller has to notice.
RETURNS

Not applicable.



CLASS: ReadingSubmission

The body a caller submits a reading with. Nine fields and three validators, and it is the parent of the screening request of Week 5 Day 1.

FIELDS

account_number - Text. The connection billed.

meter_serial - Text. The meter read.

consumer_category - Text. The category billed.

billing_period - Text. The cycle billed.

sanctioned_load_kw - Float. Above zero and not above five hundred.

cycle_days - Integer. Between the published minimum and maximum.

previous_reading, current_reading - Float. Not below zero and below the meter's ceiling.

read_type - Text. Defaults to actual where the caller does not say.

REQUIREMENTS OF THE CLASS AS A WHOLE

The four numeric bounds are declared on the fields themselves, so a body breaking one is refused with 422 before any handler runs. A handler must never be the thing that discovers a cycle of ninety days.
A field carrying a default is optional in the body; every other field is required.


VALIDATOR: account_number_is_well_formed

FUNCTION SIGNATURE

account_number_is_well_formed(cls, given)
PARAMETERS

given - Text. What the caller supplied.

PURPOSE

Refuses a malformed account number and settles a well-formed one.

REQUIREMENTS

The check is validate_account_number of Week 1 Day 5. The pattern is not written again here, so the service and the corpus cannot disagree about what an account number is.
A malformed value raises with a message stating the shape expected, in words rather than as the pattern itself.
A well-formed value is returned settled to upper case with surrounding whitespace removed, so what the handler receives is already in the platform's spelling.
RETURNS

Text, the settled value.



VALIDATOR: meter_serial_is_well_formed

FUNCTION SIGNATURE

meter_serial_is_well_formed(cls, given)
PARAMETERS

given - Text. What the caller supplied.

PURPOSE

Refuses a malformed meter serial and settles a well-formed one.

REQUIREMENTS

As account_number_is_well_formed, through validate_meter_serial.
RETURNS

Text, the settled value.



VALIDATOR: billing_period_is_well_formed

FUNCTION SIGNATURE

billing_period_is_well_formed(cls, given)
PARAMETERS

given - Text. What the caller supplied.

PURPOSE

Refuses a malformed billing period and settles a well-formed one.

REQUIREMENTS

As account_number_is_well_formed, through validate_billing_period. A month outside the twelve is refused.
RETURNS

Text, the settled value.





MODULE: metermind/api/application_factory.py

Two published names, one route handler and the factory. The factory grows on Week 2 Day 4, Week 3 Days 2 to 4, Week 5 Day 1 and Week 8 Day 3, and nothing else in the platform builds an application.



CONSTANTS FROM config/constants.py

None today.



PUBLISHED NAMES: API_PREFIX, SERVICE_NAME

API_PREFIX - Text. The prefix every route in the platform is mounted under.

SERVICE_NAME - Text. What the service calls itself in its health reply.



FUNCTION: read_health

FUNCTION SIGNATURE

read_health()
PARAMETERS

None.

PURPOSE

Answers that the service is up.

REQUIREMENTS

Returns a HealthReply carrying the published service name and a status saying it is up.
Takes nothing, reads nothing and needs no token. This is the route a monitor calls, and it must answer whether or not anything else in the platform is working.
RETURNS

A HealthReply.



FUNCTION: build_application

FUNCTION SIGNATURE

build_application()
PARAMETERS

None today. The parameter arrives on Week 3 Day 2.

PURPOSE

Builds and returns the application, assembled fresh on every call.

REQUIREMENTS

A NEW application is built on every call. Two calls must not share anything, so a test may build one without disturbing another.
The health route is mounted under API_PREFIX, answers GET, and declares HealthReply as its response model.
EVERY route the platform ever adds is mounted under API_PREFIX. A route mounted anywhere else is a route no caller can find from the published base.
RETURNS

An application.



MAIN BLOCK

Serves the application on the local host so it can be exercised from a browser or from a second terminal.



INPUT AND OUTPUT

INPUT

None. The service answers requests rather than reading a file.



RUN COMMAND

The service is started in one terminal and called from another.

python3 -m uvicorn "metermind.api.application_factory:build_application" --factory --port 8000
Then, in a second terminal:

curl -s http://127.0.0.1:8000/api/v1/health


CONSOLE OUTPUT

{"service":"metermind","status":"up"}
The interactive documentation page at http://127.0.0.1:8000/docs lists every route the platform has added so far, and every route added from here on appears on it without anything being written to put it there.



GENERATED FILES

None.



=============== WEEK 2 DAY 4 TASK ===============

The service gains its first two reading routes, and a store to keep readings in. The pricing behind them is Week 1 Day 4's, called rather than repeated.



MODULE: metermind/api/repository.py

One class today. Week 2 Day 5 adds two methods to it and Week 3 Day 1 puts a published interface above it.



CONSTANTS FROM config/constants.py

None.



CLASS: InMemoryReadingRepository

Keeps readings for as long as the process lives. Four members today: a constructor and three methods.

CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self)
PARAMETERS

None beyond self.

PURPOSE

Starts an empty store that can hand out identifiers.

REQUIREMENTS

The store starts empty, and each store counts its own identifiers. Two stores built in one process must not share either.
RETURNS

Nothing. A constructor.



METHOD: add_reading

FUNCTION SIGNATURE

add_reading(self, reading)
PARAMETERS

reading - Dictionary. The reading to store, without an identifier.

PURPOSE

Stores a reading, gives it an identifier and returns it as stored.

REQUIREMENTS

The store assigns the identifier. A caller does not supply one and cannot choose one.
Identifiers are issued in sequence and never reused within a store.
The reading is stored under that identifier with the identifier included in it.
What is returned is a COPY. A caller that later alters what it was handed must not thereby alter what the store is keeping.
RETURNS

A dictionary, the reading as stored.



METHOD: get_reading

FUNCTION SIGNATURE

get_reading(self, reading_identifier)
PARAMETERS

reading_identifier - Text. The reading to fetch.

PURPOSE

Returns one stored reading.

REQUIREMENTS

An identifier the store does not hold raises ReadingStorageError naming it.
What is returned is a copy, for the same reason as above.
RETURNS

A dictionary.



METHOD: list_readings

FUNCTION SIGNATURE

list_readings(self)
PARAMETERS

None beyond self.

PURPOSE

Returns every stored reading.

REQUIREMENTS

Every reading is returned as a copy, and the list itself is new, so a caller cannot reach into the store through what it was handed.
RETURNS

A list of dictionaries.



MODULE: metermind/api/schemas.py

Gains one model today.



CLASS: ReadingReply

FUNCTION SIGNATURE

class ReadingReply(BaseModel)
FIELDS

reading_id - Text. The identifier the store assigned.

account_number - Text.

consumer_category - Text.

units_consumed - Float.

energy_charge_inr, fixed_charge_inr, net_bill_inr - Float. The charges in rupees.

is_billable - Boolean.

refusal_reasons - List of text. Empty where the reading is billable.

PURPOSE

The shape every reading route answers with.

REQUIREMENTS

A refused reading is answered with this same model, carrying its reasons, rather than with an error. A reading that cannot be billed has still been received, and the caller is told both things at once.
RETURNS

Not applicable.



MODULE: metermind/api/routers/readings.py

The router, its store, one helper the module keeps to itself, and two routes today. Four more routes arrive on Week 2 Day 5, Week 3 Day 2 and Week 3 Day 4.



CONSTANTS FROM config/constants.py

None today.



PUBLISHED NAMES: router, reading_repository

router - The router these routes are registered on, tagged so the documentation page groups them.

reading_repository - The store the routes read and write. It is a module-level name so that build_application can replace it on Week 3 Day 2 without any route being edited.



FUNCTION: price_reading

FUNCTION SIGNATURE

price_reading(stored_reading)
PARAMETERS

stored_reading - Dictionary. A reading as the store holds it, carrying its identifier.

PURPOSE

Turns a stored reading into the reply the routes answer with.

REQUIREMENTS

The connection is built by create_service_connection of Week 1 Day 4 and every figure is read off it. NO ARITHMETIC IS DONE HERE. The service must answer with the same figures the domain produces, and the only way to be certain of that is not to compute them twice.
Units are rounded to one decimal place and every rupee figure to two.
Both the decision and the reasons are carried, whether or not the reading is billable.
RETURNS

A ReadingReply.



ROUTE: POST /readings

FUNCTION SIGNATURE

submit_reading(submitted_reading: schemas.ReadingSubmission)
PARAMETERS

submitted_reading - A ReadingSubmission, validated before the handler runs.

PURPOSE

Receives a reading, stores it and answers with it priced.

REQUIREMENTS

Answers 201 on success, because a resource was created.
A body that fails the model is refused with 422 before this handler is entered. Nothing here re-checks what the model already checked.
A reading the domain will not accept at all - an unsupported category - is refused with 422 carrying the domain's own message, and NOT STORED.
A reading the domain accepts but will not bill IS STORED and is answered with its reasons. The distinction matters: a reading that cannot be true is refused, and a reading that is true but unbillable is kept, because the exception reporting of Week 5 Day 2 is built out of exactly those.
RETURNS

A ReadingReply.



ROUTE: GET /readings/{reading_identifier}

FUNCTION SIGNATURE

read_reading(reading_identifier: str)
PARAMETERS

reading_identifier - Text, taken from the path.

PURPOSE

Returns one stored reading, priced.

REQUIREMENTS

An identifier the store does not hold is answered 404 carrying the store's own message.
The reply is built by price_reading, so a reading fetched back is priced exactly as it was when it was submitted.
RETURNS

A ReadingReply.





MODULE: metermind/api/application_factory.py

Edited today - no new top-level names. The readings router is mounted under API_PREFIX.

I

NPUT AND OUTPUT

INPUT

None. The service answers requests.



RUN COMMAND

With the service running, from a second terminal:

curl -s -X POST http://127.0.0.1:8000/api/v1/readings \
  -H "Content-Type: application/json" \
  -d '{"account_number":"ACC10000123","meter_serial":"MTR-NS-004411",
       "consumer_category":"domestic","billing_period":"2026-06","sanctioned_load_kw":3,
       "cycle_days":30,"previous_reading":14208,"current_reading":14675}'


CONSOLE OUTPUT

{"reading_id":"RDG40000001","account_number":"ACC10000123","consumer_category":"domestic",
 "units_consumed":467.0,"energy_charge_inr":2575.7,"fixed_charge_inr":150.0,
 "net_bill_inr":2854.48,"is_billable":true,"refusal_reasons":[]}
The service returns this on one line; it is wrapped above to fit the page. All nine fields of ReadingReply are present in every reply, whether or not the reading is billable.

Fetching RDG00000000, which nothing stored, answers 404.



GENERATED FILES

None. The store of this day keeps readings in memory only, and they are gone when the service stops. Week 3 Day 1 gives the service a store that survives a restart.



=============== WEEK 2 DAY 5 TASK ===============

Two mapped tables and a session factory, so the platform has an object-relational mapping to put behind the service on Week 3 Day 1. The store and the routes complete their four operations.



MODULE: metermind/api/orm_models.py

One published base, two mapped classes and one factory.



CONSTANTS FROM config/constants.py

ORM_DATABASE_PATH - Text. The database the demonstration builds the two mapped tables in, which is not the reporting database of Week 2 Day 2.

PUBLISHED NAME: Base

Base - The declarative base every mapped class inherits from. A class inheriting from it registers its table, and the factory below creates every registered table at once.



CLASS: ConnectionRow

FUNCTION SIGNATURE

class ConnectionRow(Base)
FIELDS

account_number - Text, the primary key.

consumer_name, consumer_category, tariff_code - Text, required.

sanctioned_load_kw - Float, required.

meter_serial - Text, required and unique across the table.

division, subdivision - Text, required.

PURPOSE

Maps the connection register to a table named connections.

REQUIREMENTS

The table name is declared on the class rather than left to be guessed from it.
meter_serial is unique. One meter stands against one connection, and the database is where that is enforced rather than in code that could be bypassed.
The class is not imported by name anywhere else. It does its work by existing: inheriting from Base registers its table, and the factory creates it.
RETURNS

Not applicable.



CLASS: ReadingRow

FUNCTION SIGNATURE

class ReadingRow(Base)
FIELDS

reading_id - Text, the primary key.

account_number - Text, required and indexed.

meter_serial, consumer_category - Text, required.

billing_period - Text, required and indexed.

sanctioned_load_kw - Float, required.

cycle_days - Integer, required.

previous_reading, current_reading - Float, required.

read_type - Text, required, defaulting to actual.

case_status - Text, optional. Empty until a case is moved on Week 3 Day 3.

is_billable - Boolean, optional.

PURPOSE

Maps a reading to a table named readings, as the service stores it.

REQUIREMENTS

The two columns rows are most often looked up by are indexed.
The two columns that are only known later are optional, so a reading may be stored before either is settled.
RETURNS

Not applicable.



FUNCTION: build_session_factory

FUNCTION SIGNATURE

build_session_factory(database_path)
PARAMETERS

database_path - Text or path. The SQLite file to open, created if it is not there.

PURPOSE

Opens a database, creates every mapped table that is not there, and returns something that hands out sessions.

REQUIREMENTS

BOTH tables are created, not only the one the caller happens to want. Every class that inherits from Base is registered, and creating them together is what makes that true.
Creating tables that already exist is not an error, so calling this twice against one file is safe.
Each call returns its own factory, and two sessions from it are independent: what one has written and not committed is not visible to the other.
An object read through a session remains usable after that session is closed. A caller handed a row must not have to keep a session open to read it.
RETURNS

A callable that produces sessions.



MAIN BLOCK

Builds the factory against the platform's database and prints the tables that now exist.





MODULE: metermind/api/repository.py

Gains two methods today, completing the four operations a store answers.



METHOD: replace_reading

FUNCTION SIGNATURE

replace_reading(self, reading_identifier, reading)
PARAMETERS

reading_identifier - Text. The reading to replace.

reading - Dictionary. What it is replaced with.

PURPOSE

Replaces a stored reading and returns it as stored.

REQUIREMENTS

An identifier the store does not hold raises ReadingStorageError naming it. A replacement does not create.
The identifier is KEPT. A replacement changes what is stored against an identifier, never the identifier itself.
What is returned is a copy.
RETURNS

A dictionary, the reading as stored.



METHOD: remove_reading

FUNCTION SIGNATURE

remove_reading(self, reading_identifier)
PARAMETERS

reading_identifier - Text. The reading to remove.

PURPOSE

Removes a stored reading.

REQUIREMENTS

An identifier the store does not hold raises ReadingStorageError naming it, so removing the same reading twice fails the second time.
RETURNS

Nothing.





MODULE: metermind/api/routers/readings.py

Gains two routes today.



ROUTE: PUT /readings/{reading_identifier}

FUNCTION SIGNATURE

replace_reading(reading_identifier: str, submitted_reading: schemas.ReadingSubmission)
PARAMETERS

reading_identifier - Text, taken from the path.

submitted_reading - A ReadingSubmission, validated before the handler runs.

PURPOSE

Replaces a stored reading and answers with the replacement, priced.

REQUIREMENTS

An identifier the store does not hold is answered 404.
A body the domain will not accept is answered 422.
The two are told apart. A caller replacing a reading that is not there and a caller supplying a category that does not exist have made different mistakes and are owed different answers.
The reply is the replacement priced, not the original.
RETURNS

A ReadingReply.



ROUTE: DELETE /readings/{reading_identifier}

FUNCTION SIGNATURE

remove_reading(reading_identifier: str)
PARAMETERS

reading_identifier - Text, taken from the path.

PURPOSE

Removes a stored reading.

REQUIREMENTS

Answers 204 with no body at all, because there is nothing left to describe.
An identifier the store does not hold is answered 404, so a second removal of the same reading fails rather than silently succeeding.
RETURNS

Nothing.



INPUT AND OUTPUT

INPUT

None.



RUN COMMAND

python3 -m metermind.api.orm_models


CONSOLE OUTPUT

tables: ['connections', 'readings']
With the service running, from a second terminal:

curl -s -X PUT http://127.0.0.1:8000/api/v1/readings/RDG40000001 \
  -H "Content-Type: application/json" \
  -d '{"account_number":"ACC10000123","meter_serial":"MTR-NS-004411",
       "consumer_category":"domestic","billing_period":"2026-06","sanctioned_load_kw":5,
       "cycle_days":30,"previous_reading":14208,"current_reading":14675}'

curl -s -o /dev/null -w "%{http_code}\n" -X DELETE \
  http://127.0.0.1:8000/api/v1/readings/RDG40000001
The delete answers 204.



GENERATED FILES

database/metermind_orm.sqlite - The two mapped tables. This is a different file from the reporting database of Week 2 Day 2, and deliberately so: the loader of that day rebuilds its table from the clean book on every run, and a service whose stored readings vanish on a reload is not a store.



WEEK 3



========== WEEK 3 DAY 1 TASK ===========

A published interface goes above the store, and a second store answers it against the database of Week 2 Day 5. The routes are not edited to make this work, which is the point of the day.



MODULE: metermind/api/repository.py

Gains a published field list and an abstract interface today. The in-memory store of Week 2 Day 4 now declares that it implements the interface.



CONSTANTS FROM config/constants.py

None.

PUBLISHED NAME: STORED_READING_FIELDS

STORED_READING_FIELDS - Tuple of text. The eleven fields a stored reading carries, whichever store is holding it. Both stores return exactly these, so a caller cannot tell the two apart by what comes back.



CLASS: ReadingRepository

FUNCTION SIGNATURE

class ReadingRepository(abc.ABC)
PURPOSE

The interface every store answers. It declares what a store must be able to do and implements none of it.

REQUIREMENTS

Five operations are declared abstract: add_reading, get_reading, replace_reading, list_readings and remove_reading.
A class inheriting from this and implementing only some of the five CANNOT BE CREATED AT ALL. The failure arrives when somebody tries to build the store, not later when a route calls the method nobody wrote.
The interface holds no state and no logic. Everything a store does, a store does.
RETURNS

Not applicable.



CLASS: InMemoryReadingRepository

Edited today. It now declares ReadingRepository as its parent and gains remove_reading alongside the four it already had. Its behaviour is unchanged.





MODULE: metermind/api/sql_repository.py

One class, answering the same five operations against SQLite through the mapping of Week 2 Day 5.



CONSTANTS FROM config/constants.py

READINGS_DATABASE_PATH - Text. The database opened where the caller names none.



CLASS: SqlReadingRepository

FUNCTION SIGNATURE

class SqlReadingRepository(ReadingRepository)
The store that survives a restart. Six members: a constructor and the five operations.



CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, database_path=constants.READINGS_DATABASE_PATH)
PARAMETERS

database_path - Text or path, optional. The database to open. Defaults to the published path.

PURPOSE

Opens the database, creates the tables if they are not there, and prepares to issue identifiers.

REQUIREMENTS

The session factory is obtained from build_session_factory of Week 2 Day 5, so the tables are created by the same code that creates them everywhere else.
RETURNS

Nothing. A constructor.



METHOD: add_reading

FUNCTION SIGNATURE

add_reading(self, reading)
PARAMETERS

reading - Dictionary. The reading to store, without an identifier.

PURPOSE

Stores a reading in the database and returns it as stored.

REQUIREMENTS

Answers exactly as the in-memory store answers: the store assigns the identifier, and what comes back carries STORED_READING_FIELDS and nothing else.
The row is committed before the method returns, so a reading survives the process that stored it.
A field the caller supplied that is not one of the stored fields is not written. The two stores must not diverge in what they keep.
RETURNS

A dictionary, the reading as stored.



METHOD: get_reading

FUNCTION SIGNATURE

get_reading(self, reading_identifier)
PARAMETERS

reading_identifier - Text. The reading to fetch.

PURPOSE

Returns one stored reading.

REQUIREMENTS

An identifier the database does not hold raises ReadingStorageError, with the same message shape the in-memory store uses. A caller must not be able to tell which store refused it.
RETURNS

A dictionary.



METHOD: replace_reading

FUNCTION SIGNATURE

replace_reading(self, reading_identifier, reading)
PARAMETERS

reading_identifier - Text. The reading to replace.

reading - Dictionary. What it is replaced with.

PURPOSE

Replaces a stored reading and returns it as stored.

REQUIREMENTS

An identifier the database does not hold raises ReadingStorageError.
The identifier is kept and every stored field the caller supplied is updated.
The change is committed before the method returns.
RETURNS

A dictionary, the reading as stored.



METHOD: list_readings

FUNCTION SIGNATURE

list_readings(self)
PARAMETERS

None beyond self.

PURPOSE

Returns every stored reading.

REQUIREMENTS

The order is settled by identifier, so two calls against an unchanged database answer in the same order. A paged listing built on an unstable order shows the same reading on two pages.
RETURNS

A list of dictionaries.



METHOD: remove_reading

FUNCTION SIGNATURE

remove_reading(self, reading_identifier)
PARAMETERS

reading_identifier - Text. The reading to remove.

PURPOSE

Removes a stored reading.

REQUIREMENTS

An identifier the database does not hold raises ReadingStorageError.
The removal is committed before the method returns.
RETURNS

Nothing.





MODULE: metermind/api/routers/readings.py

Edited today - no new top-level names. NOTHING IN THE ROUTES CHANGES. The whole day is demonstrated by that: a second store is written, and every route already works against it, because the routes were written against what a store does rather than against which store it is.



INPUT AND OUTPUT

INPUT

None.



RUN COMMAND

The SQL store arrives today but nothing hands it to the service until Week 3 Day 2. What proves it works is the day's testcases, which put one reading through both stores and check the two answer alike:

python3 -m pytest tests.py -q -k week3_day1


CONSOLE OUTPUT

The testcases pass. There is no demonstration block on this day.



GENERATED FILES

None until a caller names a database.



=============== WEEK 3 DAY 2 TASK ================

The service is wrapped in the layers every request passes through, told which store to keep readings in, and given password hashing for the accounts of Week 3 Day 4.



MODULE: metermind/api/application_factory.py

Gains one function today, and build_application gains a parameter.



CONSTANTS FROM config/constants.py

ORM_DATABASE_PATH - Text. The database the module opens when it is run directly, so the service that is served keeps its readings in SQL rather than in memory.



FUNCTION: choose_reading_repository

FUNCTION SIGNATURE

choose_reading_repository(database_path)
PARAMETERS

database_path - Text or path. The database the service keeps readings in, or empty.

PURPOSE

Returns the store the service will use.

REQUIREMENTS

Handed nothing, it returns the in-memory store. Handed a database to open, it returns the SQL store opened against it.
Which store is chosen is decided here and nowhere else. No route and no test reaches for a store class directly.
RETURNS

A ReadingRepository: either an InMemoryReadingRepository or a SqlReadingRepository.



FUNCTION: build_application

FUNCTION SIGNATURE

build_application(database_path="")
PARAMETERS

database_path - Text or path, optional. The database the service keeps readings in, or empty for the in-memory store.

Edited today. The factory now takes the database to open, hands it to choose_reading_repository, sets the result on the readings router, and adds the three layers below.

REQUIREMENTS

The store is set on the router's module-level name, so the routes reach it without being edited.
The rate limiter and the request log are both added, and the cross-origin policy is applied.
Handed no database, the service keeps readings in memory, which is what the --factory command of Week 2 Day 3 does.




MODULE: metermind/api/middleware.py

One published field list, two middleware classes and one function.



CONSTANTS FROM config/constants.py

REQUEST_LOG_PATH - Text. Where the request log is written.

REQUESTS_ALLOWED_PER_WINDOW, RATE_LIMIT_WINDOW_SECONDS - Integers. How many calls are allowed and over how long.

ALLOWED_ORIGINS - Tuple of text. The origins a browser may call the service from.

PUBLISHED NAME: REQUEST_LOG_FIELDS

REQUEST_LOG_FIELDS - Tuple of text. The five fields written for every request, in the order they are written: received_at, method, path, status_code and duration_ms.



CLASS: RequestLogMiddleware

Writes one line for every request the service answers. Two members.



CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, application, log_path=constants.REQUEST_LOG_PATH)
PARAMETERS

application - The application being wrapped.

log_path - Text or path, optional. Where the log is written.

PURPOSE

Wraps the application and makes sure the log can be written to.

REQUIREMENTS

The parent is initialised with the application.
The folder the log sits in is created here rather than on the first request, so the first request is not the one that discovers it is missing.
RETURNS

Nothing. A constructor.



METHOD: dispatch

FUNCTION SIGNATURE

dispatch(self, request, call_next)
PARAMETERS

request - The incoming request.

call_next - Callable. What passes the request further down the stack.

PURPOSE

Times the request, lets it through, and writes one line about it.

REQUIREMENTS

The request is timed around the call, so the duration recorded is the time the service took.
The line carries the five published fields in the published order, separated so a reader can split it back into five.
The line is written AFTER the answer is known, because the status code is one of the fields.
The answer is returned untouched. A log that alters what a caller receives is not a log.
One request writes exactly one line, whether it succeeded or failed.
RETURNS

The answer, unchanged.



CLASS: FixedWindowRateLimiter

Refuses a caller that has made too many requests inside one window. Two members.



CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, application, allowed=constants.REQUESTS_ALLOWED_PER_WINDOW,
         window_seconds=constants.RATE_LIMIT_WINDOW_SECONDS)
PARAMETERS

application - The application being wrapped.

allowed - Integer, optional. Calls allowed in one window.

window_seconds - Integer, optional. How long a window lasts.

PURPOSE

Wraps the application and prepares to count callers.

REQUIREMENTS

Both limits are parameters with published defaults, so a testcase may impose a tighter limit without waiting a minute to see it work.
RETURNS

Nothing. A constructor.



METHOD: dispatch

FUNCTION SIGNATURE

dispatch(self, request, call_next)
PARAMETERS

request - The incoming request.

call_next - Callable. What passes the request further down the stack.

PURPOSE

Counts the caller's requests in the current window and refuses the ones past the limit.

REQUIREMENTS

Callers are counted separately. One caller exhausting its allowance must not refuse another.
The window is FIXED, not rolling: when the clock moves into a new window every count starts again from nothing.
A request past the limit is answered 429 with a message saying so, and IS NOT PASSED DOWN. A limiter that counts but still serves the request is not a limiter.
A request inside the limit is passed down and its answer returned unchanged.
RETURNS

The answer, or a 429.



FUNCTION: add_cross_origin_policy

FUNCTION SIGNATURE

add_cross_origin_policy(application)
PARAMETERS

application - The application to apply the policy to.

PURPOSE

Names the origins a browser may call this service from.

REQUIREMENTS

Only the published origins are allowed. A policy allowing every origin is not a policy.
The four methods the service answers are named, and credentials are permitted.
The application is returned so the caller may chain the call.
RETURNS

The application.



MAIN BLOCK

Prints the log fields, the rate limit and the origins the policy allows.





MODULE: metermind/api/password_hashing.py

One published hasher and two functions. The accounts of Week 3 Day 4 sign up and sign in through these.



CONSTANTS FROM config/constants.py

None.

PUBLISHED NAME: hasher

hasher - The password hasher, built once at module level and shared. It carries the algorithm and its settings, so neither function chooses them.



FUNCTION: hash_password

FUNCTION SIGNATURE

hash_password(plain_password)
PARAMETERS

plain_password - Text. The password as the caller typed it.

PURPOSE

Returns a hash that may be stored in place of the password.

REQUIREMENTS

What is returned NEVER CONTAINS THE PASSWORD, in any form. This is the whole point of the function.
Hashing the same password twice returns two different hashes, because each carries its own salt. Two accounts with the same password must not be visibly the same in storage.
Both hashes still verify against that password.
RETURNS

Text, the stored form.



FUNCTION: verify_password

FUNCTION SIGNATURE

verify_password(plain_password, hashed_password)
PARAMETERS

plain_password - Text. The password offered.

hashed_password - Text. The stored form to check it against.

PURPOSE

States whether the password offered is the one the stored hash was made from.

REQUIREMENTS

Returns True only for the right password.
A wrong password returns False rather than raising, and so does a stored value that is not a hash at all. A sign-in route must be able to answer a bad attempt, not fall over on it.
RETURNS

A boolean.



MAIN BLOCK

Hashes a password, prints the beginning of the stored form, and verifies the right password and a wrong one.



INPUT AND OUTPUT

INPUT

None.



RUN COMMAND

python3 -m metermind.api.password_hashing
python3 -m metermind.api.middleware
To put the service on the SQL store instead of in memory, run the module rather than the factory command:

python3 -m metermind.api.application_factory


CONSOLE OUTPUT

the stored hash begins: $argon2id$v=19$m=65536,t=3,p=4$... and then a salt that differs every time
the right password verifies : True
a different one does not    : False
fields written for every request: ('received_at', 'method', 'path', 'status_code', 'duration_ms')
60 requests are allowed in each 60 second window
origins the browser may call from: ('http://localhost:3000', 'https://billing.example.in')


GENERATED FILES

output/logs/requests.log - One line for every request the service answers, in the five published fields.



============== WEEK 3 DAY 3 TASK ===============

A case walks a ladder, only an inspector may move it, and every move is written down.



MODULE: metermind/api/case_transitions.py

One published map and one function. The ladder is data, not a run of conditions.



CONSTANTS FROM config/constants.py

INITIAL_CASE_STATUS - Text. Where a case stands before anybody has moved it.

PUBLISHED NAME: ALLOWED_TRANSITIONS

ALLOWED_TRANSITIONS - Dictionary. All six statuses the platform knows - raised, assigned, inspected, regularised, billed_back and closed_no_fault - mapped to the statuses it may move to. Three of them map to nothing, and those are the ends of the ladder: a case that has reached one is closed and moves no further.



FUNCTION: move_case_status

FUNCTION SIGNATURE

move_case_status(current_status, wanted_status)
PARAMETERS

current_status - Text. Where the case stands.

wanted_status - Text. Where it is asked to go.

PURPOSE

Returns the status a case moves to, and refuses a move the ladder does not publish.

REQUIREMENTS

A status the platform does not know raises MeterMindError naming it.
A move the ladder does not allow raises MeterMindError stating WHERE THE CASE COULD HAVE GONE INSTEAD, or that it is closed where it could have gone nowhere. Refusing without saying what was permitted leaves the caller guessing.
A move the ladder allows returns the status moved to.
THE LADDER GOES ONE WAY, with one exception the platform publishes: a case that has been inspected may be sent back to be assigned again, because a re-visit is a real thing that happens.
RETURNS

Text, the status moved to.

MAIN BLOCK

Walks two permitted moves and one refused one, printing each.





MODULE: metermind/api/access_control.py

One published field list, one published security scheme and four functions today, with a fifth arriving on Week 3 Day 4.

CONSTANTS FROM config/constants.py

TOKEN_SECRET_ENVIRONMENT_NAME - Text. The environment variable the signing secret is read from.

DEVELOPMENT_SECRET - Text. The secret used where the environment names none.

TOKEN_VALID_MINUTES - Integer. How long a token is good for.

INSPECTOR_ROLE - Text. The role permitted to move a case.

AUDIT_TRAIL_PATH - Text. Where the audit trail is written.

PUBLISHED NAME: AUDIT_TRAIL_FIELDS

AUDIT_TRAIL_FIELDS - Tuple of text. The six columns of the audit trail, in order: recorded_at, actor, role, reading_id, from_status and to_status.

PUBLISHED NAME: bearer_scheme

bearer_scheme - The security scheme the guarded routes depend on. Declaring it is what makes the interactive documentation page show an Authorize button and a padlock against every guarded route, so the service can be exercised from the browser without a terminal. It is declared not to raise on its own, so a missing token reaches the platform's own handling rather than being refused by the scheme.



FUNCTION: read_signing_secret

FUNCTION SIGNATURE

read_signing_secret()
PARAMETERS

None.

PURPOSE

Returns the secret tokens are signed and read with.

REQUIREMENTS

The environment is read first and the published development secret is used where it names none, so the platform runs out of the box and can still be given a real secret in service.
Both signing and reading go through this one function. A token signed with one secret and read with another is not readable, and having one source is what prevents that.
RETURNS

Text.



FUNCTION: issue_token

FUNCTION SIGNATURE

issue_token(subject, role)
PARAMETERS

subject - Text. Who the token is for.

role - Text. What they are permitted to do.

PURPOSE

Returns a signed token carrying who the holder is, what role they hold and when it stops being valid.

REQUIREMENTS

The token carries the subject, the role and an expiry set the published number of minutes ahead.
The expiry is computed against a clock that carries its time zone, so a service in one zone and a caller in another agree on when the token dies.
The token is signed. Anyone may read what is inside it; nobody without the secret can make one the platform will accept.
RETURNS

Text, the token.



FUNCTION: read_token

FUNCTION SIGNATURE

read_token(token)
PARAMETERS

token - Text. The token offered.

PURPOSE

Returns what a valid token carries, and refuses one that is not valid.

REQUIREMENTS

A token that cannot be read raises 401 with a message that says so and NOTHING MORE. Expired, signed elsewhere, altered or absent are all one answer to a caller: telling them which one tells an attacker which one too.
A valid token returns its contents.
RETURNS

A dictionary, what the token carries.



FUNCTION: require_inspector

FUNCTION SIGNATURE

require_inspector(carried=Depends(bearer_scheme))
PARAMETERS

carried - Supplied by the security scheme rather than by the caller. The credentials on the request, where there are any.

PURPOSE

A dependency that admits only an inspector, and is refused for anybody else.

REQUIREMENTS

A request with no token at all is answered 401 through read_token.
A readable token whose role is not the inspector role is answered 403, naming the role required.
401 AND 403 ARE DIFFERENT ANSWERS TO DIFFERENT QUESTIONS: the first says the platform does not know who you are, the second says it knows and you may not. A route that answers 401 to both cannot be reasoned about.
A route depending on this receives what the token carried, so it need not read it again.
RETURNS

A dictionary, what the token carried.



FUNCTION: record_audit_entry

FUNCTION SIGNATURE

record_audit_entry(actor, role, reading_identifier, from_status, to_status,
                   trail_path=constants.AUDIT_TRAIL_PATH)
PARAMETERS

actor - Text. Who made the move.

role - Text. The role they held.

reading_identifier - Text. The case moved.

from_status, to_status - Text. Where it went from and to.

trail_path - Text or path, optional. Where the trail is written.

PURPOSE

Appends one line to the audit trail and reports where it wrote it.

REQUIREMENTS

The trail is APPENDED TO, never rewritten. An audit trail that can be replaced is not one.
The header is written only when the file is being created, so appending does not scatter headers through it.
The time recorded carries its time zone.
The six published fields are written in the published order.
The parent folder is created if it is not there.
RETURNS

A path, the file written.



MAIN BLOCK

Issues an inspector token, prints its beginning, and prints what it reads back as.





MODULE: metermind/api/schemas.py

Gains two models today.



CLASS: CaseStatusRequest

FUNCTION SIGNATURE

class CaseStatusRequest(BaseModel)
FIELDS

wanted_status - Text. Where the case is asked to go.

noted_by - Text. Who is moving it.

PURPOSE

The body a case move is asked for with.

REQUIREMENTS

Who is moving the case is required, not inferred from the token. The token says which role, and the body says which person, and the audit trail carries both.
RETURNS

Not applicable.



CLASS: CaseStatusReply

FUNCTION SIGNATURE

class CaseStatusReply(BaseModel)
FIELDS

reading_id - Text.

from_status, to_status - Text. Where the case went from and to.

recorded_by - Text. Who moved it.

PURPOSE

The shape a case move is answered with.

REQUIREMENTS

Both ends of the move are reported, so the caller can see what the case was before without having fetched it first.
RETURNS

Not applicable.





MODULE: metermind/api/routers/readings.py

Gains one route today.



ROUTE: PATCH /readings/{reading_identifier}/status

FUNCTION SIGNATURE

change_case_status(reading_identifier: str, wanted: schemas.CaseStatusRequest,
                   carried=Depends(require_inspector))
PARAMETERS

reading_identifier - Text, taken from the path.

wanted - A CaseStatusRequest.

carried - Supplied by require_inspector. The route cannot be entered without an inspector's token.

PURPOSE

Moves a case along the ladder and writes the move down.

REQUIREMENTS

The guard is a dependency, so a request without an inspector's token never reaches the body.
A reading the store does not hold is answered 404.
A case that has never been moved is treated as standing at the published initial status.
A move the ladder refuses is answered 409, carrying the ladder's own message. 409 rather than 422: the body was well formed and the request was understood, and it is the state of the case that makes it impossible.
A permitted move is stored, and only then written to the audit trail. The trail records what happened, not what was attempted.
The audit entry carries the person from the body and the role from the token.
RETURNS

A CaseStatusReply.



INPUT AND OUTPUT

INPUT

None.



RUN COMMAND

python3 -m metermind.api.case_transitions


CONSOLE OUTPUT

raised               -> assigned             assigned
assigned             -> inspected            inspected
raised               -> closed_no_fault      refused: a case at raised may move to assigned, not to closed_no_fault
metermind/api/access_control.py carries no demonstration today. It gets one on Week 3 Day 4, once the dependency that reads a token off a request is written.



GENERATED FILES

output/audit_trail.csv - One line for every case move the service accepts, in the six published fields. Created by the first accepted move.



============== WEEK 3 DAY 4 TASK ==============



Accounts, sign-in, and a listing that needs a token and comes back a page at a time.



MODULE: metermind/api/access_control.py

Gains one function today.



FUNCTION: require_signed_in

FUNCTION SIGNATURE

require_signed_in(carried=Depends(bearer_scheme))
PARAMETERS

carried - Supplied by the security scheme. The credentials on the request, where there are any.

PURPOSE

A dependency that admits any caller holding a valid token, whatever their role.

REQUIREMENTS

A request with no token, or one that cannot be read, is answered 401.
A readable token is admitted whatever role it carries. This guard asks who you are; it does not ask what you may do.
RETURNS

A dictionary, what the token carried.





MODULE: metermind/api/schemas.py

Gains one model today.

CLASS: PagedReadings

FUNCTION SIGNATURE

class PagedReadings(BaseModel)
FIELDS

readings - List of ReadingReply. The readings on this page.

page - Integer. Which page this is.

page_size - Integer. How many a page holds.

total - Integer. How many readings the filters matched altogether.

PURPOSE

The shape the listing answers with.

REQUIREMENTS

total counts what the filters matched, NOT what this page holds. A caller cannot work out how many pages there are from a page alone, so the count is carried.
RETURNS

Not applicable.





MODULE: metermind/api/routers/user_accounts.py

The router, the account store, four models and two routes.



CONSTANTS FROM config/constants.py

CONSUMER_ROLE - Text. The role an account is given where it names none.



PUBLISHED NAMES: router, accounts

router - The router these two routes are registered on.

accounts - The account store, a module-level mapping keyed by account number.



CLASS: AccountRequest

FUNCTION SIGNATURE

class AccountRequest(BaseModel)
FIELDS

account_number - Text. The connection the account is for.

email_address - Text. Where a reply could be sent.

password - Text. The password chosen.

role - Text, defaulting to the published consumer role.

PURPOSE

The body an account is created with.

REQUIREMENTS

The role is optional and defaults to the consumer role, so an ordinary sign-up need not name one.


VALIDATOR: account_number_is_well_formed

FUNCTION SIGNATURE

account_number_is_well_formed(cls, given)
PARAMETERS

given - Text. What the caller supplied.

PURPOSE

Refuses a malformed account number and settles a well-formed one.

REQUIREMENTS

As on Week 2 Day 3, through validate_account_number.
RETURNS

Text, the settled value.



VALIDATOR: account_email_address_is_well_formed

FUNCTION SIGNATURE

account_email_address_is_well_formed(cls, given)
PARAMETERS

given - Text. What the caller supplied.

PURPOSE

Refuses an address no reply could be sent to, and settles a well-formed one.

REQUIREMENTS

The check is validate_email_address of Week 1 Day 5.
A well-formed address is returned settled to lower case with surrounding whitespace removed, so one address cannot be signed up twice in two spellings.
RETURNS

Text, the settled value.



CLASS: AccountReply

FUNCTION SIGNATURE

class AccountReply(BaseModel)
FIELDS

account_number, email_address, role - Text.

PURPOSE

The shape a sign-up is answered with.

REQUIREMENTS

THE PASSWORD IS NOT A FIELD, in any form. Nothing the service returns ever carries it or its hash.
RETURNS

Not applicable.



CLASS: LoginRequest

FUNCTION SIGNATURE

class LoginRequest(BaseModel)
FIELDS

account_number, password - Text.

PURPOSE

The body a sign-in is asked for with.

RETURNS

Not applicable.



CLASS: TokenReply

FUNCTION SIGNATURE

class TokenReply(BaseModel)
FIELDS

access_token - Text. The token issued.

token_type - Text. How it is to be presented.

role - Text. The role it carries.

PURPOSE

The shape a sign-in is answered with.

RETURNS

Not applicable.



ROUTE: POST /accounts

FUNCTION SIGNATURE

sign_up(wanted: AccountRequest)
PARAMETERS

wanted - An AccountRequest.

PURPOSE

Creates an account and answers with it.

REQUIREMENTS

Answers 201 on success.
An account number already signed up is answered 409 and THE EXISTING ACCOUNT IS NOT OVERWRITTEN. Silently replacing an account would let anybody take one over by signing up again.
What is stored is the hash from hash_password, never the password.
The reply carries the account number, the address and the role, and nothing else.
RETURNS

An AccountReply.



ROUTE: POST /accounts/login

FUNCTION SIGNATURE

log_in(wanted: LoginRequest)
PARAMETERS

wanted - A LoginRequest.

PURPOSE

Signs a caller in and issues a token.

REQUIREMENTS

The password is checked with verify_password against the stored hash.
An account number nobody has signed up and a wrong password are answered THE SAME WAY, with 401 and one message. Answering them differently tells a caller which account numbers exist.
A correct sign-in answers with a token from issue_token carrying the account's role.
RETURNS

A TokenReply.





MODULE: metermind/api/routers/readings.py

Gains one route today.

ROUTE: GET /readings

FUNCTION SIGNATURE

list_readings(consumer_category: str = Query(default=None),
              read_type: str = Query(default=None), page: int = Query(default=1, ge=1),
              page_size: int = Query(default=20, ge=1, le=200),
              carried=Depends(require_signed_in))
PARAMETERS

consumer_category - Text, optional. Narrows the listing to one category.

read_type - Text, optional. Narrows it to one kind of read.

page - Integer, at least one. Which page to return.

page_size - Integer, between one and two hundred. How many a page holds.

carried - Supplied by require_signed_in.

PURPOSE

Returns a page of stored readings, priced, narrowed by whichever filters were given.

REQUIREMENTS

The route needs a token of any role. The meter reader who submits a reading needs none; the book of every reading is not public.
The bounds on the paging are declared on the parameters, so a page size of ten thousand is refused 422 before the handler runs.
A filter not given narrows nothing. Two filters given are both applied.
total counts the readings the filters matched, before the page was cut out of them.
Two consecutive pages hold no reading in common, and together hold every reading the filters matched.
Every reading on the page is priced by price_reading, so the listing and the single fetch report the same figures.
RETURNS

A PagedReadings.





MODULE: metermind/api/application_factory.py

Edited today - no new top-level names. The accounts router is mounted under API_PREFIX.



INPUT AND OUTPUT

INPUT

None.



RUN COMMAND

python3 -m metermind.api.access_control
Then, with the service running, from a second terminal:

curl -s -X POST http://127.0.0.1:8000/api/v1/accounts \
  -H "Content-Type: application/json" \
  -d '{"account_number":"ACC10000123","email_address":"meena@example.in",
       "password":"Chennai#2026"}'

curl -s -X POST http://127.0.0.1:8000/api/v1/accounts/login \
  -H "Content-Type: application/json" \
  -d '{"account_number":"ACC10000123","password":"Chennai#2026"}'


CONSOLE OUTPUT

issued: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ...
reads back as: {'sub': 'je/1180', 'role': 'inspector', 'exp': 1786648972}
{"account_number":"ACC10000123","email_address":"meena@example.in","role":"consumer"}
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...","token_type":"bearer","role":"consumer"}
The expiry differs on every run, because it is set from the clock at the moment the token is issued, and the token differs on every sign-in. Listing the readings without a token answers 401; with one, 200.



GENERATED FILES

None. Accounts live for as long as the service runs.



=============== WEEK 3 DAY 5 TASK ===============



The first model. One preparation pipeline every model in the platform is fitted through, a baseline to beat, and the split every later comparison is made on.



MODULE: metermind/exception_models/init.py

Package marker. Empty.





MODULE: metermind/exception_models/feature_pipeline.py

Four published names and one function. EVERY model in Weeks 3 to 5 is fitted through this one preparation, which is what makes two of them comparable at all.



CONSTANTS FROM config/constants.py

CLEAN_READING_BOOK_PATH - Text. The book the demonstration prepares.



PUBLISHED NAMES: MODELLING_NUMBER_COLUMNS, MODELLING_CATEGORY_COLUMNS, MODELLING_COLUMNS, EXCEPTION_COLUMN

MODELLING_NUMBER_COLUMNS - Tuple of text. The ten columns treated as numbers.

MODELLING_CATEGORY_COLUMNS - Tuple of text. The five columns treated as categories.

MODELLING_COLUMNS - Tuple of text. The two above, together. Derived from them rather than listed again, so the three can never disagree.

EXCEPTION_COLUMN - Text. The column every model learns.



FUNCTION: build_feature_pipeline

FUNCTION SIGNATURE

build_feature_pipeline()
PARAMETERS

None.

PURPOSE

Returns the preparation that turns a reading book into numbers a model can be fitted on.

REQUIREMENTS

The numeric columns have missing values filled and are then rescaled, so no column dominates another by the size of its units.
The categoric columns are widened into indicator columns.
A category NEVER SEEN WHILE FITTING must not raise when it is met later. A model in service meets spellings the training book did not carry, and refusing to score them is not an option.
A category too rare to be worth its own column is grouped rather than given one.
The preparation is returned UNFITTED. Fitting it on data the model will later be scored against would leak that data into the model.
Returned as one object, so a model carries its preparation with it and a reloaded model prepares its input the same way.
RETURNS

A column transformer, unfitted.



MAIN BLOCK

Prepares two thousand rows and prints how many columns went in and how many numbers came out.





MODULE: metermind/exception_models/baseline_model.py

One published name and six functions. The baseline every later family is measured against.



CONSTANTS FROM config/constants.py

EXCEPTION_CLASSES - Tuple of text. The five classes the platform publishes.

HELD_OUT_SHARE - Float. The share of the book kept back for scoring.

MODEL_SEED - Integer. The seed every split and every model in the platform is settled with.

CLEAN_READING_BOOK_PATH, BASELINE_MODEL_PATH, BASELINE_SCORES_PATH - Text. The book read and the two files written.

PUBLISHED NAME: EXCEPTION_CLASSES

EXCEPTION_CLASSES - Tuple of text, taken from config/constants.py and published here so the modelling modules need not reach past this one for it.



FUNCTION: split_readings

FUNCTION SIGNATURE

split_readings(book)
PARAMETERS

book - DataFrame. The clean reading book.

PURPOSE

Splits the book into rows to fit on and rows to score against.

REQUIREMENTS

The split is STRATIFIED by the exception class, so each class keeps the same share on both sides. Two of the five classes are rare, and an unstratified split can leave one of them almost absent from the scoring rows.
The split is settled by the published seed, so asking twice gives the same rows. Two models compared on different rows are not compared at all.
A row is on one side or the other and never on both, and the two sides together are the whole book.
Only the modelling columns are carried into the fitting rows; the class column is carried separately.


RETURNS

Four objects, in the order the underlying split returns them: the fitting columns, the held-out columns, the fitting classes and the held-out classes.



FUNCTION: train_baseline_model

FUNCTION SIGNATURE

train_baseline_model(fitting_columns, fitting_classes)
PARAMETERS

fitting_columns - DataFrame. The rows to fit on.

fitting_classes - Series. Their exception classes.

PURPOSE

Fits the baseline model and returns it fitted.

REQUIREMENTS

The preparation and the decision are held in ONE OBJECT, so nothing can be fitted on prepared data by accident and a saved model carries its preparation with it. Its two steps are named prepare and decide, and every model family written this week and next is built the same way, so one testcase can reach into any of them for the columns the preparation was given.
The decision step is settled by the published seed and given enough iterations to settle.
The model learns ALL FIVE published classes, not only the common ones.
RETURNS

A fitted model.



FUNCTION: score_exception_model

FUNCTION SIGNATURE

score_exception_model(model, held_out_columns, held_out_classes)
PARAMETERS

model - A fitted model.

held_out_columns - DataFrame. The rows kept back.

held_out_classes - Series. Their true classes.

PURPOSE

Scores a model on rows it was not fitted on, overall and class by class.

REQUIREMENTS

Both an overall accuracy and a per-class report are returned. ACCURACY ALONE IS NOT ENOUGH HERE: two of the five classes are rare, and a model that never predicts either can still look accurate.
A class the model never predicted is scored zero rather than raising.
RETURNS

A dictionary of two entries: accuracy and per_class.



FUNCTION: save_model

FUNCTION SIGNATURE

save_model(model, model_path)
PARAMETERS

model - A fitted model.

model_path - Text or path. Where to write it.

PURPOSE

Writes a fitted model to disk and reports where it wrote it.

REQUIREMENTS

The parent folder is created if it is not there.
What is written is the whole fitted object, preparation included.
RETURNS

The path written.



FUNCTION: load_model

FUNCTION SIGNATURE

load_model(model_path)
PARAMETERS

model_path - Text or path. The model to read.

PURPOSE

Reads a fitted model back from disk.

REQUIREMENTS

A model saved and reloaded reaches EXACTLY the same decisions on the same rows. A model that decides differently after a restart cannot be put in service.
RETURNS

A fitted model.



FUNCTION: predict_exception

FUNCTION SIGNATURE

predict_exception(model, readings)
PARAMETERS

model - A fitted model.

readings - DataFrame. Readings to classify.

PURPOSE

Returns the class the model gives each reading.

REQUIREMENTS

Only the published modelling columns are handed to the model, so a book carrying extra columns is classified the same as one that does not.
Every class returned is one of the five published classes.
RETURNS

A list of text, one class per reading, in the order supplied.



MAIN BLOCK

Splits the clean book, fits the baseline, scores it, saves the model and the scores, and prints the accuracy.



INPUT AND OUTPUT

INPUT

processed_data/readings_clean.csv - Written by Week 2 Day 1.



RUN COMMAND

python3 -m metermind.exception_models.feature_pipeline
python3 -m metermind.exception_models.baseline_model


CONSOLE OUTPUT

15 columns in, 30 numbers out
accuracy: 0.7991
The accuracy moves a little from one machine to another, because a model fitted on a different numeric library does not land on the same third decimal. No testcase pins a score.



GENERATED FILES

artifacts/baseline_exception.joblib - The fitted baseline.

output/baseline_scores.json - The overall accuracy and the per-class report.



WEEK 4



=============== WEEK 4 DAY 1 TASK ==============



Two more families on the same preparation, and the question the accuracy of Week 3 Day 5 does not answer: whether the model can read the classes that matter most.



MODULE: metermind/exception_models/baseline_model.py

Gains one published name and one function today, and two functions gain a parameter.

PUBLISHED NAME: FITTING_ROUNDS_LIMIT

FITTING_ROUNDS_LIMIT - Integer. How many rounds the baseline is given to settle.



FUNCTION: build_baseline_model

FUNCTION SIGNATURE

build_baseline_model(class_weight=None)
PARAMETERS

class_weight - Text or nothing, optional. How the classes are weighted while fitting.

PURPOSE

Returns the baseline model UNFITTED, so it can be handed to a cross-validation that will fit it itself.

REQUIREMENTS

Building and fitting are SEPARATE STEPS from today. Week 4 Day 2 scores each family over five folds and must fit it five times, which is impossible if building it also fits it.
The preparation and the decision are held in one object, as on Week 3 Day 5.
Weighted or not, the model is settled by the published seed.
RETURNS

An unfitted model.



FUNCTION: split_readings

FUNCTION SIGNATURE

split_readings(book, columns=None)
PARAMETERS

book - DataFrame. The clean reading book, as before.

columns - Sequence of text, optional. The columns to split on.

Edited today. Handed no columns it splits on the published modelling set, exactly as before. Week 4 Day 3 splits on the widened set through this same function.



FUNCTION: train_baseline_model

Edited today - it now builds through build_baseline_model rather than assembling the model itself, so there is one place a baseline is defined.





MODULE: metermind/exception_models/tree_models.py

Five functions. Two families that read a book differently from the baseline, and the measurement that shows what weighting the classes buys.



CONSTANTS FROM config/constants.py

DECISION_TREE_DEPTH_LIMIT - Integer. How deep one tree may grow.

RANDOM_FOREST_TREE_COUNT, RANDOM_FOREST_DEPTH_LIMIT - Integers. How many trees the forest holds and how deep each may grow.

MODEL_SEED - Integer.

CLEAN_READING_BOOK_PATH, DECISION_TREE_MODEL_PATH, RANDOM_FOREST_MODEL_PATH - Text.



FUNCTION: build_decision_tree_model

FUNCTION SIGNATURE

build_decision_tree_model(class_weight=None)
PARAMETERS

class_weight - Text or nothing, optional.

PURPOSE

Returns one decision tree, unfitted, on the shared preparation.

REQUIREMENTS

The depth is limited to the published figure. A tree grown without a limit memorises the book it was fitted on and reads a new one badly.
The same preparation as every other family, so the three are comparable.
Settled by the published seed.
RETURNS

An unfitted model.



FUNCTION: build_random_forest_model

FUNCTION SIGNATURE

build_random_forest_model(class_weight=None)
PARAMETERS

class_weight - Text or nothing, optional.

PURPOSE

Returns a random forest, unfitted, on the shared preparation.

REQUIREMENTS

The published number of trees, each limited to the published depth.
Fitted on one worker rather than many, so the result does not depend on how many processors the machine has. A model that answers differently on a larger machine cannot be compared with one fitted on a smaller.
Settled by the published seed.
RETURNS

An unfitted model.



FUNCTION: train_decision_tree

FUNCTION SIGNATURE

train_decision_tree(fitting_columns, fitting_classes, class_weight=None)
PARAMETERS

fitting_columns - DataFrame. The rows to fit on.

fitting_classes - Series. Their exception classes.

class_weight - Text or nothing, optional.

PURPOSE

Builds and fits a decision tree.

REQUIREMENTS

Built through build_decision_tree_model and then fitted. The model is not assembled again here.
RETURNS

A fitted model.



FUNCTION: train_random_forest

FUNCTION SIGNATURE

train_random_forest(fitting_columns, fitting_classes, class_weight=None)
PARAMETERS

fitting_columns - DataFrame. The rows to fit on.

fitting_classes - Series. Their exception classes.

class_weight - Text or nothing, optional.

PURPOSE

Builds and fits a random forest.

REQUIREMENTS

Built through build_random_forest_model and then fitted.
RETURNS

A fitted model.



FUNCTION: compare_class_weighting

FUNCTION SIGNATURE

compare_class_weighting(fitting_columns, held_out_columns, fitting_classes,
                        held_out_classes)
PARAMETERS

fitting_columns, fitting_classes - The rows to fit on and their classes.

held_out_columns, held_out_classes - The rows kept back and their true classes.

PURPOSE

Fits the forest twice, once with the classes weighted and once without, and reports what changed for each class.

REQUIREMENTS

Both models are fitted on the same rows and scored on the same rows. Only the weighting differs.
RECALL IS REPORTED CLASS BY CLASS, not as one number. The question this function exists to answer is whether the rare classes are being found, and an average hides exactly that.
The lowest recall across the five classes is reported for each, because the class the model reads worst is the one that decides whether the model is fit to use.
A class the model never predicted scores zero rather than raising.
Every one of the five published classes appears in the report, in the published order, whether or not the model ever predicted it.
RETURNS

A dictionary of two entries, unweighted and balanced, each holding recall_by_class and lowest_recall.



MAIN BLOCK

Splits the clean book, fits a tree and a forest, saves both, and prints each path with the score it reached on the rows kept back.



INPUT AND OUTPUT

INPUT

processed_data/readings_clean.csv - Written by Week 2 Day 1.



RUN COMMAND

python3 -m metermind.exception_models.tree_models


CONSOLE OUTPUT

artifacts/tree_exception.joblib 0.8676
artifacts/forest_exception.joblib 0.884
Both figures move a little from one machine to another. The forest reading the hardest class at least as well as the single tree is what the day is judged on, not the third decimal.



GENERATED FILES

artifacts/tree_exception.joblib - The fitted decision tree.

artifacts/forest_exception.joblib - The fitted random forest.



============== WEEK 4 DAY 2 TASK ===============

A fourth family, and a comparison that does not rest on one lucky split.



MODULE: metermind/exception_models/cross_validation.py

One published field list and four functions.



CONSTANTS FROM config/constants.py

SUPPORT_VECTOR_REGULARISATION - Float. How hard the fourth family is held back from fitting the book too closely.

CROSS_VALIDATION_FOLDS - Integer. How many folds a family is scored over.

MODEL_SEED - Integer.

CLEAN_READING_BOOK_PATH, CROSS_VALIDATION_PATH - Text.

PUBLISHED NAME: CROSS_VALIDATION_FIELDS

CROSS_VALIDATION_FIELDS - Tuple of text. The three columns written: model, fold and accuracy.



FUNCTION: build_support_vector_model

FUNCTION SIGNATURE

build_support_vector_model(class_weight=None)
PARAMETERS

class_weight - Text or nothing, optional.

PURPOSE

Returns a linear support vector model, unfitted, on the shared preparation.

REQUIREMENTS

The same preparation as the other three families.
Held back by the published regularisation and settled by the published seed.
This family REPORTS NO CONFIDENCE, only a decision. That is why Week 4 Day 4 cannot consider it for champion: an operating rule works by holding a class back until its confidence clears a floor, and there is no confidence here to compare a floor against.
RETURNS

An unfitted model.



FUNCTION: every_candidate_model

FUNCTION SIGNATURE

every_candidate_model(class_weight=None)
PARAMETERS

class_weight - Text or nothing, optional. Passed to each family.

PURPOSE

Returns all four candidate families, unfitted, keyed by name.

REQUIREMENTS

All four are returned UNFITTED, so a caller may fit each as many times as it needs.
Each is built by its own builder rather than assembled here.
The names are the names the written file and the champion of Week 4 Day 4 use.
RETURNS

A dictionary of four unfitted models.



FUNCTION: cross_validate_models

FUNCTION SIGNATURE

cross_validate_models(fitting_columns, fitting_classes, folds=None)
PARAMETERS

fitting_columns - DataFrame. The rows to score over.

fitting_classes - Series. Their exception classes.

folds - Integer, optional. How many folds. Defaults to the published figure.

PURPOSE

Scores every family over the same stratified folds and returns every fold's score.

REQUIREMENTS

The folds are STRATIFIED, so each fold carries every class in roughly the share the book carries it. A fold missing one of the rare classes scores a model on a question it was never asked.
EVERY FAMILY IS SCORED OVER THE SAME FOLDS. Four families scored on four different splits are four numbers that cannot be compared.
The folds are settled by the published seed, so the comparison can be repeated.
Every family is scored the same number of times, and that number is the fold count.
Fitted on one worker, for the reason given on Week 4 Day 1.
Every fold's score is kept, not only the mean. The mean alone cannot show a family that is excellent on four folds and poor on the fifth.
RETURNS

A dictionary keyed by family name, each holding a list of one score per fold.



FUNCTION: fold_spread

FUNCTION SIGNATURE

fold_spread(fold_scores)
PARAMETERS

fold_scores - List of floats. One family's scores.

PURPOSE

Returns how far apart a family's best and worst folds were.

REQUIREMENTS

The spread is never negative, and never wider than the range the scores themselves span.
A family with a high mean and a wide spread is a family that got lucky somewhere, and this is the number that shows it.
RETURNS

A float.



FUNCTION: write_cross_validation

FUNCTION SIGNATURE

write_cross_validation(scored, where)
PARAMETERS

scored - Dictionary. What cross_validate_models returned.

where - Text or path. The file to write.

PURPOSE

Writes one row for every family and fold.

REQUIREMENTS

The three published columns, in the published order, with a header row.
ONE ROW PER FAMILY PER FOLD - four families over five folds is twenty rows, not four.
Folds are numbered from one, as a reader would count them.
The parent folder is created if it is not there.
RETURNS

A path, the file written.



MAIN BLOCK

Cross-validates all four families on the clean book, writes the file, and prints each family's mean and spread.



INPUT AND OUTPUT

INPUT

processed_data/readings_clean.csv - Written by Week 2 Day 1.



RUN COMMAND

python3 -m metermind.exception_models.cross_validation
About thirty seconds: four families over five folds is twenty fits.



CONSOLE OUTPUT

baseline         mean 0.7236  spread 0.0109
decision_tree    mean 0.8602  spread 0.0105
random_forest    mean 0.8924  spread 0.0074
support_vector   mean 0.7943  spread 0.0158
Asked twice on one machine these are identical, because the folds and every family are settled by the published seed. Across machines the fourth decimal moves, so what the day is judged on is the ordering of the families and the shape of the table, not the digits.



GENERATED FILES

output/cross_validation.csv - Twenty rows: every family's score on every fold.



=============== WEEK 4 DAY 3 TASK ===============

Three columns the reading book does not carry, derived from the ones it does, and the measurement that shows whether they earned their place.



MODULE: metermind/exception_models/feature_pipeline.py

Gains two published names and one function today, and build_feature_pipeline gains a parameter. Every model builder written on Week 3 Day 5, Week 4 Day 1 and Week 4 Day 2 gains the same parameter on the same day, in the same position and with the same default, so any of them can be fitted on the widened columns: build_baseline_model, build_decision_tree_model, build_random_forest_model, build_support_vector_model and every_candidate_model all become (class_weight=None, widened=False).



PUBLISHED NAMES: DERIVED_NUMBER_COLUMNS, WIDENED_MODELLING_COLUMNS

DERIVED_NUMBER_COLUMNS - Tuple of text. The three columns derived today, named consumption_ratio_to_average, load_factor and meter_age_years.

WIDENED_MODELLING_COLUMNS - Tuple of text. The published modelling columns and the three derived ones. Derived from the two rather than listed again.



FUNCTION: modelling_columns

FUNCTION SIGNATURE

modelling_columns(widened=False)
PARAMETERS

widened - Boolean, optional. Whether the derived columns are wanted.

PURPOSE

Returns whichever column set the caller is working with.

REQUIREMENTS

Asking without the derived columns returns exactly what Week 3 Day 5 published, so nothing fitted before today changes shape.
RETURNS

A tuple of text.



FUNCTION: build_feature_pipeline

FUNCTION SIGNATURE

build_feature_pipeline(widened=False)
PARAMETERS

widened - Boolean, optional. Whether the three derived columns are prepared too.

Edited today. Handed widened, it prepares those three as numbers alongside the rest; handed nothing it behaves exactly as before.



MODULE: metermind/exception_models/feature_engineering.py

One published name and five functions. Each of the first three adds one column and changes nothing else.

CONSTANTS FROM config/constants.py

HOURS_IN_A_DAY - Integer.

MODEL_SEED - Integer.

CLEAN_READING_BOOK_PATH, WIDENED_READINGS_PATH, FEATURE_LIFT_PATH - Text.

MEASUREMENT_DECIMAL_PLACES - Integer. How many places a published score carries, so a file and the run that wrote it say the same number.

PUBLISHED NAME: DAYS_IN_A_YEAR

DAYS_IN_A_YEAR - Float. Days in a year including the leap quarter, used to turn a span of days into years.



FUNCTION: add_consumption_ratio_to_average

FUNCTION SIGNATURE

add_consumption_ratio_to_average(book)
PARAMETERS

book - DataFrame. A reading book.

PURPOSE

Adds a column measuring this cycle's consumption against what this connection normally uses.

REQUIREMENTS

The book handed in is NOT ALTERED. A copy is returned. A function that widens its argument in place makes the order of a pipeline matter in ways nobody can see.
A cycle equal to the connection's own average must come out at exactly one, so the column can be read without knowing its scale.
A connection with no history to average against cannot be divided by. Such a row is treated as ordinary rather than dropped or left empty, because it is the ratio that is unknown, not the reading.
This is the column that separates genuine_high_usage from everything else: high consumption on a connection that is always high is not the same event as high consumption on one that never is.
RETURNS

A DataFrame, the book with one more column.



FUNCTION: add_load_factor

FUNCTION SIGNATURE

add_load_factor(book)
PARAMETERS

book - DataFrame. A reading book.

PURPOSE

Adds a column measuring consumption against what the sanctioned load could physically have drawn.

REQUIREMENTS

The book handed in is not altered.
The figure is the units used over the units the sanctioned load could draw across the cycle.
A value ABOVE ONE IS PHYSICALLY IMPOSSIBLE and points at a load on file that is wrong, which is what a tariff mismatch is. A very low value points at a meter that has stopped. One column carries both signals, at its two ends.
RETURNS

A DataFrame, the book with one more column.



FUNCTION: add_meter_age_years

FUNCTION SIGNATURE

add_meter_age_years(book)
PARAMETERS

book - DataFrame. A reading book.

PURPOSE

Adds a column holding how old the meter was when the cycle ended.

REQUIREMENTS

The book handed in is not altered.
The age is the span between the meter's installation and the end of the cycle, in years.
A date that cannot be read leaves the age empty rather than raising. The preparation of Week 3 Day 5 fills a missing number, so an empty age costs the row nothing.
RETURNS

A DataFrame, the book with one more column.



FUNCTION: widen_readings

FUNCTION SIGNATURE

widen_readings(book)
PARAMETERS

book - DataFrame. A reading book.

PURPOSE

Adds all three derived columns.

REQUIREMENTS

The three are added by calling the three functions above, never by repeating what they do.
EXACTLY THREE COLUMNS ARE ADDED, and no column the book already carried is altered.
The result carries WIDENED_MODELLING_COLUMNS among its columns.
RETURNS

A DataFrame, the book with three more columns.



FUNCTION: measure_feature_lift

FUNCTION SIGNATURE

measure_feature_lift(book)
PARAMETERS

book - DataFrame. A reading book.

PURPOSE

Fits the same family twice, on the narrow book and on the widened one, and reports what the three columns bought.

REQUIREMENTS

The same family, the same seed and the same split both times. ONLY THE COLUMN SET DIFFERS, or the difference measured is not the columns.
Three figures are reported: the narrow score, the widened score, and the lift between them.
All three are rounded to the published number of places, and THE LIFT IS THE DIFFERENCE BETWEEN THE TWO ROUNDED FIGURES. A reader must be able to subtract the first two and get the third; a lift computed at full precision and then rounded does not always agree with them.
RETURNS

A dictionary of three entries: narrow, widened and lift.



MAIN BLOCK

Widens the whole clean book and writes it, measures the lift on a sample, writes the three figures, and prints them.



INPUT AND OUTPUT

INPUT

processed_data/readings_clean.csv - Written by Week 2 Day 1.



RUN COMMAND

python3 -m metermind.exception_models.feature_engineering


CONSOLE OUTPUT

narrow   0.885
widened  0.9137
lift     0.0287
These move a little from one machine to another. What must hold is that the lift is positive and that the three figures agree with one another.



GENERATED FILES

processed_data/readings_widened.csv - The clean book with the three derived columns.

output/feature_lift.json - The three figures, carrying the same values the run printed.



=============== WEEK 4 DAY 4 TASK ===============

Not every mistake costs the same. Calling an honest consumer a thief costs more than missing a meter fault, and today the platform chooses its model and its thresholds on that rather than on accuracy.



MODULE: metermind/exception_models/champion_model.py

Four published names and six functions.



CONSTANTS FROM config/constants.py

EXCEPTION_CLASSES - Tuple of text. The five classes.

MEASUREMENT_DECIMAL_PLACES - Integer.

CLEAN_READING_BOOK_PATH, CHAMPION_MODEL_PATH, OPERATING_RULE_PATH - Text.

PUBLISHED NAME: COST_MATRIX

COST_MATRIX - Dictionary of dictionaries. What each mistake costs: for every true class, the cost of calling it each of the five. Its diagonal is zero, because getting an answer right costs nothing. THE MATRIX IS NOT SYMMETRIC, and that is the point of it: calling a genuine high-usage cycle a tamper is the most expensive entry in it, far dearer than the reverse.



PUBLISHED NAMES: TAMPER_FLOORS, FAULT_FLOORS

Two tuples of floats. The confidence floors the search of this day tries for the two classes worth holding back.

PUBLISHED NAME: MODELS_THAT_REPORT_CONFIDENCE

MODELS_THAT_REPORT_CONFIDENCE - Tuple of text. The three families that can carry an operating rule. The fourth reports a decision and no confidence, so a floor has nothing to compare against.



FUNCTION: choose_champion

FUNCTION SIGNATURE

choose_champion(fitting_columns, fitting_classes, folds=None)
PARAMETERS

fitting_columns - DataFrame. The rows to score over.

fitting_classes - Series. Their exception classes.

folds - Integer, optional.

PURPOSE

Returns the family that scored best across the folds, and every family's mean.

REQUIREMENTS

The families are scored by cross_validate_models of Week 4 Day 2, not by a comparison written again here.
ONLY THE FAMILIES THAT REPORT A CONFIDENCE ARE CONSIDERED. Three are compared, not four, because the champion must be able to carry an operating rule.
Both the winner and the mean of every family considered are returned, so the choice can be read rather than taken on trust.
RETURNS

A tuple: the winning family's name, and a dictionary of every considered family's mean.



FUNCTION: expected_cost

FUNCTION SIGNATURE

expected_cost(truth, predicted)
PARAMETERS

truth - Sequence. The true classes.

predicted - Sequence. What the model said.

PURPOSE

Returns what a set of predictions cost on average, under the published matrix.

REQUIREMENTS

Each pair is charged at the matrix entry for that true class and that prediction, and the total is divided by how many there were.
A perfect prediction costs EXACTLY ZERO, and any mistake costs more than zero.
The two sequences must be the same length; being handed different lengths is an error, not something to work around.
RETURNS

A float.



FUNCTION: predict_with_rule

FUNCTION SIGNATURE

predict_with_rule(model, columns, tamper_floor, fault_floor)
PARAMETERS

model - A fitted model that reports confidence.

columns - DataFrame. The rows to classify.

tamper_floor, fault_floor - Float. The confidence each of those two classes must reach before it is allowed to stand.

PURPOSE

Classifies rows, holding back the two expensive classes until the model is confident enough to say them.

REQUIREMENTS

The model's confidence across all five classes is read, not only its decision.
Where the leading class is one of the two guarded ones and its confidence is below that class's floor, THE NEXT MOST LIKELY CLASS IS TAKEN INSTEAD. The row is still classified; it is not dropped and it is not left empty.
A class with no floor stands whatever its confidence.
Floors of zero must reproduce exactly what the model would have said unaided, so the rule can be shown to change nothing when it is switched off.
Every class returned is one of the five published classes.
RETURNS

A list of text, one class per row, in the order supplied.



FUNCTION: choose_operating_rule

FUNCTION SIGNATURE

choose_operating_rule(model, held_out_columns, held_out_classes)
PARAMETERS

model - A fitted champion.

held_out_columns - DataFrame. The rows kept back.

held_out_classes - Series. Their true classes.

PURPOSE

Searches the published floors and returns the pair that costs least.

REQUIREMENTS

Every combination of the published floors is tried, and each is costed by expected_cost.
The pair kept is the cheapest.
THE RULE CHOSEN IS NEVER DEARER THAN TAKING THE MODEL'S OWN ANSWER, because floors of zero are among those tried and reproduce it exactly. A search that could come back worse than doing nothing is a search with a fault in it.
The rule is chosen on the rows KEPT BACK, never on the rows the model was fitted on.
RETURNS

A dictionary of three entries: tamper_floor, fault_floor and expected_cost.



FUNCTION: save_champion

FUNCTION SIGNATURE

save_champion(model, rule, model_path, rule_path)
PARAMETERS

model - A fitted champion.

rule - Dictionary. The operating rule.

model_path, rule_path - Text or path. Where each is written.

PURPOSE

Writes the champion and its rule, and reports where it wrote them.

REQUIREMENTS

THE MODEL AND ITS RULE ARE WRITTEN TOGETHER. A champion loaded without the rule it was chosen with decides differently from the champion that was measured.
Every figure in the written rule is rounded to the published number of places, so the file and the run that wrote it say the same numbers.
Both parent folders are created if they are not there.
A champion saved and reloaded with its rule reaches exactly the same decisions.
RETURNS

A tuple of two paths.



MAIN BLOCK

Widens the clean book, chooses the champion across the folds, fits it, searches the floors, saves both, and prints the choice, the cost of the model's unaided answer, and the rule.



INPUT AND OUTPUT

INPUT

processed_data/readings_clean.csv - Written by Week 2 Day 1.



RUN COMMAND

python3 -m metermind.exception_models.champion_model
About forty seconds.



CONSOLE OUTPUT

only the families that report a confidence can carry an operating rule, so the support vector
is not considered:
chosen: random_forest {'baseline': 0.7236, 'decision_tree': 0.8602, 'random_forest': 0.8924}
argmax cost: 0.3129
rule: {'tamper_floor': 0.6, 'fault_floor': 0.0, 'expected_cost': 0.3083}
Three families here against four on Week 4 Day 2, for the reason the first line gives. The rule's cost is below the unaided cost, which is what the day is judged on.



GENERATED FILES

artifacts/champion_exception.joblib - The fitted champion. Read by Week 4 Day 5, Week 5 Day 1, Week 5 Day 2 and the predict_reading_exception tool of Week 7 Day 4.

output/operating_rule.json - The two floors and the cost they reached.



============== WEEK 4 DAY 5 TASK ===============

The five thousand waiting readings are classified and sorted into the five queues the company actually works, one file each.



MODULE: metermind/exception_models/investigation_queues.py

Two published names and three functions.



CONSTANTS FROM config/constants.py

QUEUE_FILE_PATHS - Dictionary. Each exception class mapped to the file its queue is written to.

READING_BOOK_PREDICT_PATH, CHAMPION_MODEL_PATH, OPERATING_RULE_PATH - Text.



PUBLISHED NAMES: QUEUES, QUEUE_BY_DECISION

QUEUES - Tuple of text. The queue names, taken from the published mapping rather than listed again.

QUEUE_BY_DECISION - Dictionary. Each decided class mapped to where its queue is written. THERE IS ONE QUEUE FOR EVERY PUBLISHED CLASS AND NO CLASS WITHOUT ONE, so no decision can leave a reading with nowhere to go.



FUNCTION: sort_into_queues

FUNCTION SIGNATURE

sort_into_queues(book, decided)
PARAMETERS

book - DataFrame. The readings classified.

decided - Sequence. The class decided for each, in the same order.

PURPOSE

Splits the book into one frame per queue.

REQUIREMENTS

The book handed in is not altered; the decision is attached to a copy.
EVERY ROW LANDS IN EXACTLY ONE QUEUE. The counts across the five queues add back to the rows handed in, and no row appears in two.
The queue a reading lands in is the class it was decided to be, not a rule applied again here.
A queue that nothing was sorted into is still present, holding nothing. A missing queue and an empty queue are different answers, and the office needs the second.
Each queue's rows are renumbered from zero, so a queue file reads as a list rather than as a scatter of the original row numbers.
RETURNS

A dictionary keyed by queue name, each holding a DataFrame.



FUNCTION: queue_counts

FUNCTION SIGNATURE

queue_counts(sorted_out)
PARAMETERS

sorted_out - Dictionary. What sort_into_queues returned.

PURPOSE

Returns how many readings are waiting in each queue.

REQUIREMENTS

One entry per queue, including the queues holding nothing.
RETURNS

A dictionary of integers.



FUNCTION: write_queue_files

FUNCTION SIGNATURE

write_queue_files(sorted_out, paths=None)
PARAMETERS

sorted_out - Dictionary. What sort_into_queues returned.

paths - Dictionary, optional. Where each queue is written. Defaults to the published mapping.

PURPOSE

Writes one file per queue and reports where each went.

REQUIREMENTS

FIVE FILES ARE WRITTEN, one per queue, and each carries a header row whether or not it holds any readings.
Parent folders are created if they are not there.
Returns the path of each queue, keyed by queue name.
RETURNS

A dictionary of paths.



MAIN BLOCK

Widens the waiting readings, loads the champion and its rule, classifies them under the rule, sorts them, writes the five files and prints the counts.



INPUT AND OUTPUT

INPUT

data/reading_book_predict.csv - The 5,000 readings waiting to be classified.

artifacts/champion_exception.joblib and output/operating_rule.json - Written by Week 4 Day 4. This day cannot run before it.



RUN COMMAND

python3 -m metermind.exception_models.investigation_queues


CONSOLE OUTPUT

{'genuine_high_usage': 2342, 'estimated_read': 1253, 'meter_fault': 600, 'tamper_suspected': 273, 'tariff_mismatch': 532}
The five counts add to 5,000, which is the check the day is judged on. The counts themselves move with the model.



GENERATED FILES

output/queue_no_action.csv - The readings decided genuine_high_usage. Nobody is sent.

output/queue_meter_reading.csv - The readings decided estimated_read. A reader is sent.

output/queue_metering.csv - The readings decided meter_fault. The metering team is sent.

output/queue_vigilance.csv - The readings decided tamper_suspected. Vigilance is sent, and this is the queue the operating rule of Week 4 Day 4 guards most closely.

output/queue_billing.csv - The readings decided tariff_mismatch. Billing reviews the sanctioned load on file.



WEEK 5



=============== WEEK 5 DAY 1 TASK ==============

The champion of Week 4 Day 4 goes behind a route, and the two spellings problems the raw book carries are settled at the door rather than inside a model.



MODULE: metermind/api/schemas.py

Gains two models and two validators today, and ReadingSubmission gains one optional field.



CONSTANTS FROM config/constants.py

CONSUMER_CATEGORY_CORRECTIONS - Dictionary. The nine spellings the field application produced, mapped to the three the platform bills.



CLASS: ReadingSubmission

Edited today. It gains read_date, an optional field, and the two validators below.



VALIDATOR: spelling_is_settled_at_the_door

FUNCTION SIGNATURE

spelling_is_settled_at_the_door(cls, given)
PARAMETERS

given - Text. The consumer category as the caller wrote it.

PURPOSE

Settles a category that is merely spelled differently, and lets anything else through to be refused later.

REQUIREMENTS

The value is settled to lower case with surrounding whitespace removed before anything else.
A published misspelling is corrected to the category it means.
A value that is neither a category nor a known misspelling is RETURNED UNCHANGED, not refused here. The domain refuses it, and the service answers with the domain's own message. Correcting is this validator's business; deciding what exists is not.
RETURNS

Text, the settled value.



VALIDATOR: date_is_readable

FUNCTION SIGNATURE

date_is_readable(cls, given)
PARAMETERS

given - Text or nothing. The read date as the caller wrote it.

PURPOSE

Accepts a read date in any of the shapes the field applications write, and returns it in one shape.

REQUIREMENTS

Nothing supplied is accepted, because the field is optional.
All four shapes the raw book carries are accepted, the same four Week 2 Day 1 reads.
What is returned is always the ONE shape the platform uses, whichever shape came in. The service must not hand four spellings of a date to anything downstream.
A value in none of the four shapes is refused with a message saying so.
RETURNS

Text, the date in one shape, or nothing.



CLASS: ScreeningRequest

FUNCTION SIGNATURE

class ScreeningRequest(ReadingSubmission)
FIELDS

Everything ReadingSubmission carries, and thirteen more the model needs: units_consumed, twelve_month_average_units, same_month_last_year_units, consecutive_estimated_reads, days_since_actual_read, neighbourhood_average_units, arrears_inr, payment_defaults_last_year, seal_check_result, meter_make, division, meter_install_date and cycle_end_date.

PURPOSE

The body a screening is asked for with.

REQUIREMENTS

IT INHERITS FROM ReadingSubmission rather than restating its fields, so the identifier checks and the two settlings above apply here without being written twice.
The thirteen added fields are the ones the champion was fitted on and the three derived columns are built from. A screening cannot be answered without them.
RETURNS

Not applicable.



CLASS: ScreeningReply

FUNCTION SIGNATURE

class ScreeningReply(BaseModel)
FIELDS

account_number, billing_period - Text. Which reading was screened.

exception_class - Text. What the model decided, under the operating rule.

confidence - Float. How confident it was in that class.

goes_to - Text. The queue file the reading would be sorted into.

PURPOSE

The shape a screening is answered with.

REQUIREMENTS

The decision is reported with the confidence behind it. An inspector sent out on a decision is entitled to know how sure the platform was.
RETURNS

Not applicable.





MODULE: metermind/api/routers/screening.py

The router, three published names, one loader and one route.



CONSTANTS FROM config/constants.py

CHAMPION_MODEL_PATH, OPERATING_RULE_PATH - Text. The champion and its rule.

QUEUE_FILE_PATHS - Dictionary. Where each decided class is queued.



PUBLISHED NAMES: router, champion_model_path, operating_rule_path, loaded_champion

champion_model_path and operating_rule_path are module-level names so a testcase can point this route at a champion it fitted itself. loaded_champion is a dictionary, empty until the first call, holding the champion under model and its operating rule under rule once they have been read.



FUNCTION: load_champion_once

FUNCTION SIGNATURE

load_champion_once()
PARAMETERS

None.

PURPOSE

Returns the champion and its rule, reading them from disk the first time and not again.

REQUIREMENTS

The model is read ONCE FOR THE LIFE OF THE SERVICE, not once per request. A forest of two hundred trees read from disk on every call is a service nobody can use.
The model and its rule are read TOGETHER, for the reason Week 4 Day 4 gives.
A service with no champion fitted answers 503 with a message saying so. 503 rather than 500: nothing is broken, the platform is not ready, and those are different things to whoever is on call.
RETURNS

A tuple: the fitted model and its rule.



ROUTE: POST /screening

FUNCTION SIGNATURE

screen_reading(submitted_reading: schemas.ScreeningRequest,
               carried=Depends(require_signed_in))
PARAMETERS

submitted_reading - A ScreeningRequest.

carried - Supplied by require_signed_in.

PURPOSE

Puts one reading through the champion under its operating rule and answers with the class, the confidence and the queue.

REQUIREMENTS

The route needs a token of any role.
The reading is widened by widen_readings of Week 4 Day 3, so the three derived columns are built the same way here as they were when the champion was fitted.
The class is decided by predict_with_rule, under the saved rule, NOT by taking the model's unaided answer.
The confidence reported is the confidence IN THE CLASS THAT WAS RETURNED. Where the rule held a class back, the class returned is not the model's leading one, and reporting the leading one's confidence beside a different class would be a lie.
The queue reported is read from the published mapping, so the route and Week 4 Day 5 can never disagree about where a reading goes.
The class returned is always one of the five published classes.
RETURNS

A ScreeningReply.





MODULE: metermind/api/application_factory.py

Edited today - no new top-level names. The screening router is mounted under API_PREFIX.



INPUT AND OUTPUT

INPUT

artifacts/champion_exception.joblib and output/operating_rule.json - Written by Week 4 Day 4. Without them the route answers 503.



RUN COMMAND

With the service running and a token in hand, from a second terminal:

curl -s -X POST http://127.0.0.1:8000/api/v1/screening \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"account_number":"ACC10000123","meter_serial":"MTR-NS-004411",
       "consumer_category":"domestic","billing_period":"2026-06","sanctioned_load_kw":5,
       "cycle_days":30,"previous_reading":14208,"current_reading":14675,
       "read_type":"actual","read_date":"2026-07-01","units_consumed":467.0,
       "twelve_month_average_units":180.0,"same_month_last_year_units":195.0,
       "consecutive_estimated_reads":0,"days_since_actual_read":30,
       "neighbourhood_average_units":210.0,"arrears_inr":0.0,
       "payment_defaults_last_year":0,"seal_check_result":"intact","meter_make":"Genus",
       "division":"North","meter_install_date":"2024-08-14","cycle_end_date":"2026-06-30"}'


CONSOLE OUTPUT

{"account_number":"ACC10000123","billing_period":"2026-06","exception_class":"meter_fault",
 "confidence":0.5374,"goes_to":"queue_metering.csv"}
Returned on one line and wrapped above to fit the page. The class and the confidence move with the champion; what must hold is that the class is one of the five published and the queue is that class's queue. Without a token the route answers 401.



GENERATED FILES

None.





============== WEEK 5 DAY 2 TASK ==============

Accuracy is one number and this platform has five classes, two of them rare. Today the champion is reported class by class, with the confusion behind it.



MODULE: metermind/exception_models/exception_report.py

One published field list and three functions.



CONSTANTS FROM config/constants.py

CLEAN_READING_BOOK_PATH, CHAMPION_MODEL_PATH, EXCEPTION_REPORT_PATH - Text.

PUBLISHED NAME: EXCEPTION_REPORT_FIELDS

EXCEPTION_REPORT_FIELDS - Tuple of text. The four columns of the report: exception_class, precision, recall and support.



FUNCTION: per_class_scores

FUNCTION SIGNATURE

per_class_scores(truth, predicted)
PARAMETERS

truth - Sequence. The true classes.

predicted - Sequence. What the champion said.

PURPOSE

Returns precision, recall and support for every published class.

REQUIREMENTS

ALL FIVE PUBLISHED CLASSES APPEAR, in the published order, whether or not the model ever predicted them. A class missing from a report reads as a class with nothing to answer for.
A class the model never predicted scores zero rather than raising.
Precision and recall are different questions and both are reported. Of the readings sent to vigilance, how many deserved it, is precision; of the readings that deserved it, how many were sent, is recall. A platform can be excellent at one and useless at the other.
The support is how many rows truly belonged to that class, and the supports add back to the rows scored.
RETURNS

A dictionary keyed by class, each holding precision, recall and support.



FUNCTION: confusion_frame

FUNCTION SIGNATURE

confusion_frame(truth, predicted)
PARAMETERS

truth - Sequence. The true classes.

predicted - Sequence. What the champion said.

PURPOSE

Returns the confusion matrix as a labelled table.

REQUIREMENTS

FIVE ROWS BY FIVE COLUMNS, both labelled with the published classes in the published order, so a reader can tell which way round it is without counting.
Each row totals the support of that class, and the whole table totals the rows scored.
The diagonal over the total is the accuracy. The table and the overall figure must agree.
RETURNS

A DataFrame, five by five.



FUNCTION: write_exception_report

FUNCTION SIGNATURE

write_exception_report(truth, predicted, where)
PARAMETERS

truth - Sequence. The true classes.

predicted - Sequence. What the champion said.

where - Text or path. The file to write.

PURPOSE

Writes one row per class and a total row.

REQUIREMENTS

The four published columns, in the published order.
ONE ROW PER CLASS AND ONE TOTAL ROW, and the total row is marked so it cannot be read as a sixth class.
The total row's support is the sum of the class supports.
Every figure is rounded to four places.
The parent folder is created if it is not there.
Week 7 Day 4 reads the precision out of this file to tell the assistant how often a class is right, so the file's shape is part of the platform rather than a report nobody reads.
RETURNS

A path, the file written.



MAIN BLOCK

Scores the champion on the rows kept back, prints the confusion table, writes the report and prints where it wrote it.



INPUT AND OUTPUT

INPUT

processed_data/readings_clean.csv and artifacts/champion_exception.joblib.



RUN COMMAND

python3 -m metermind.exception_models.exception_report


CONSOLE OUTPUT

                    genuine_high_usage  estimated_read  meter_fault  tamper_suspected  tariff_mismatch
genuine_high_usage               2500               43           26                 9               15
estimated_read                     71             1323            0                 0                0
meter_fault                        69               38          556                65               59
tamper_suspected                    7                0           40               266                0
tariff_mismatch                     0                0            1                 0              517
written: output/exception_report.csv
The table reads down the rows for what a reading truly was and across the columns for what the champion called it. The counts move with the champion; the table totalling the rows scored does not.



GENERATED FILES

output/exception_report.csv - Five class rows and one total row.



=============== WEEK 5 DAY 3 TASK ===============

Attention, written out. Three functions, no library that does it for you.



MODULE: metermind/message_intelligence/init.py

Package marker. Empty.



MODULE: metermind/message_intelligence/attention.py

Three functions. Nothing else in the platform imports them; they exist so the mechanism behind every model of Weeks 6 to 8 is understood rather than taken on faith.



CONSTANTS FROM config/constants.py

None.



FUNCTION: softmax_rows

FUNCTION SIGNATURE

softmax_rows(scores)
PARAMETERS

scores - Array-like. Scores, the last dimension being the one turned into weights.

PURPOSE

Turns each row of scores into weights that add to one.

REQUIREMENTS

EVERY ROW ADDS TO EXACTLY ONE, and no weight is negative.
The largest score in each row is taken off before anything is exponentiated. Without that step a large score overflows and the row comes back empty; with it the answer is unchanged, because subtracting a constant from a row leaves its weights the same.
A row of scores in the hundreds must come back with finite weights.
Only the last dimension is turned into weights; a two-dimensional input comes back with the same shape.
RETURNS

An array of the same shape.



FUNCTION: attention_weights

FUNCTION SIGNATURE

attention_weights(queries, keys)
PARAMETERS

queries - Array-like. One row per position asking.

keys - Array-like. One row per position being asked about.

PURPOSE

Returns how much each asking position attends to each position asked about.

REQUIREMENTS

The result is square in the number of positions when queries and keys are the same length, and each row adds to one.
The scores are SCALED BY THE SIZE OF A KEY before they are turned into weights. Without the scaling, long keys produce large scores, the weights collapse onto one position, and attention stops attending.
The weights are produced by softmax_rows, not by a second implementation.
RETURNS

An array of weights, one row per asking position.



FUNCTION: scaled_dot_product_attention

FUNCTION SIGNATURE

scaled_dot_product_attention(queries, keys, values)
PARAMETERS

queries, keys - Array-like. As above.

values - Array-like. What is carried back, one row per position asked about.

PURPOSE

Returns each asking position's weighted view of the values.

REQUIREMENTS

The weights come from attention_weights.
WHAT COMES OUT IS SHAPED BY THE VALUES, NOT BY THE KEYS. One row per asking position, and as many numbers in each row as a value carries. Keys and values may carry different widths, and the result must follow the values.
RETURNS

An array.



MAIN BLOCK

Prints that every row of a softmax adds to one, and the shape three positions attending over three produce.



INPUT AND OUTPUT

INPUT

None. The demonstration makes its own numbers.



RUN COMMAND

python3 -m metermind.message_intelligence.attention


CONSOLE OUTPUT

every row of a softmax adds to one: [1. 1. 1.]
three positions attending over three, four numbers each -> (3, 4)


GENERATED FILES

None.



WEEK 5 DAY 4 TASK

A complaint as received carries a quoted reply, a greeting, a sign-off and a signature block. None of that is the complaint. Today it comes off, and nothing else does.



MODULE: metermind/message_intelligence/text_cleaning.py

Six published patterns and seven functions. Every model that reads a complaint from Week 5 Day 5 onwards reads what comes out of here.



CONSTANTS FROM config/constants.py

COMPLAINT_MESSAGES_PATH, CLEAN_COMPLAINTS_PATH - Text.



PUBLISHED NAMES: QUOTED_REPLY_PATTERN, GREETING_PATTERN, SIGN_OFF_PATTERN, SIGNATURE_PATTERN, COMPLAINT_REFERENCE_PATTERN, WHITESPACE_PATTERN

Six compiled patterns, each declared once at the top of the module and named by the function that uses it. Each matches one kind of wrapping the corpus carries.



FUNCTION: strip_quoted_reply

FUNCTION SIGNATURE

strip_quoted_reply(message)
PARAMETERS

message - Text. One complaint as received.

PURPOSE

Removes the quoted reply a message carries.

REQUIREMENTS

Quoted lines, forwarded headers and the line introducing a quotation all go, together with what follows them.
THE NEW MESSAGE STAYS. The consumer's own words are what the model must read, and removing them along with the quotation would leave nothing to classify.
RETURNS

Text.



FUNCTION: strip_greeting_and_sign_off

FUNCTION SIGNATURE

strip_greeting_and_sign_off(message)
PARAMETERS

message - Text.

PURPOSE

Removes the greeting at the top and the sign-off at the bottom.

REQUIREMENTS

Only a line that is WHOLLY a greeting or a sign-off goes. A sentence that happens to contain one of those words stays, because it is the complaint.
Both go in one call.
RETURNS

Text.



FUNCTION: strip_signature

FUNCTION SIGNATURE

strip_signature(message)
PARAMETERS

message - Text.

PURPOSE

Removes the signature block a field officer or a consumer leaves.

REQUIREMENTS

A line that is wholly a contact number or a staff identifier goes.
A number quoted inside a sentence stays. A consumer writing that their meter reads a number is not signing off.
RETURNS

Text.



FUNCTION: normalise_whitespace

FUNCTION SIGNATURE

normalise_whitespace(message)
PARAMETERS

message - Text.

PURPOSE

Puts the message on one line with single spaces.

REQUIREMENTS

Line breaks become spaces, runs of spaces collapse to one, and the ends are trimmed.
Removing wrapping leaves gaps behind, and a model that counts words must not see one gap as different from another.
RETURNS

Text.



FUNCTION: clean_message

FUNCTION SIGNATURE

clean_message(message)
PARAMETERS

message - Any. One complaint, which may not be text.

PURPOSE

Puts one message through the whole cleaning.

REQUIREMENTS

Every step is done by calling the functions above, never by repeating their patterns.
The complaint reference is removed as well. THIS IS DELIBERATE: a reference is an identifier the corpus already carries in its own column, and leaving it in the text would let a model learn the reference instead of the complaint.
A value that is not text is turned into text rather than raising, because a corpus read from CSV carries empty cells.
NO MESSAGE IS EMPTIED. Every message in the corpus still says something after cleaning; a cleaning that leaves nothing has removed the complaint.
RETURNS

Text.



FUNCTION: clean_messages

FUNCTION SIGNATURE

clean_messages(messages)
PARAMETERS

messages - Sequence. Messages to clean.

PURPOSE

Cleans a whole sequence.

REQUIREMENTS

One cleaned message out for every message in, in the same order.
This is the function the classifier pipeline of Week 5 Day 5 carries as its first step, so it is declared at module level and not inside another function. A pipeline whose first step is a function defined inside something else CANNOT BE SAVED AND RELOADED.
RETURNS

A list of text.



FUNCTION: clean_corpus

FUNCTION SIGNATURE

clean_corpus(messages_path, clean_path)
PARAMETERS

messages_path - Text or path. The corpus to clean.

clean_path - Text or path. Where the cleaned corpus is written.

PURPOSE

Cleans a whole corpus, writes it with the cleaned text alongside the original, and reports what it did.

REQUIREMENTS

The cleaned text is added as a column; THE ORIGINAL IS KEPT. A cleaning that cannot be checked against what it was given is a cleaning nobody can trust.
NO MESSAGE IS LOST. The rows written are the rows read.
The parent folder is created if it is not there.
Reports how many messages were cleaned and the length of the shortest cleaned message, which is the figure that shows nothing was emptied.
RETURNS

A dictionary of two entries: messages and shortest.



MAIN BLOCK

Cleans the whole complaint corpus and prints what it did.



INPUT AND OUTPUT

INPUT

data/complaint_messages.csv - The 5,000 complaints as received.



RUN COMMAND

python3 -m metermind.message_intelligence.text_cleaning


CONSOLE OUTPUT

{'messages': 5000, 'shortest': 93}
The shortest cleaned message still carries ninety-three characters, which is the check that nothing was emptied.



GENERATED FILES

processed_data/complaints_clean.csv - The corpus with a clean_text column beside the original.



============== WEEK 5 DAY 5 TASK ==============

Two classifiers over the complaint corpus: what the complaint is about, and how quickly it must be answered.



MODULE: metermind/message_intelligence/complaint_classifier.py

Five functions.



CONSTANTS FROM config/constants.py

TEXT_MINIMUM_DOCUMENT_COUNT, TEXT_MAXIMUM_FEATURES - Integers. How rare a term may be before it is dropped, and how many terms are kept at most.

HELD_OUT_SHARE, MODEL_SEED - Float and integer.

COMPLAINT_MESSAGES_PATH, COMPLAINT_CATEGORY_MODEL_PATH, COMPLAINT_URGENCY_MODEL_PATH, COMPLAINT_SCORES_PATH - Text.

COMPLAINT_CATEGORIES - Tuple of text. The five categories a complaint may be about: high_bill, no_supply, meter_problem, connection_request and payment_issue.

COMPLAINT_URGENCIES - Tuple of text. The three urgencies the service publishes: routine, priority and emergency. Nothing outside these two sets may be given to a complaint.



FUNCTION: build_text_pipeline

FUNCTION SIGNATURE

build_text_pipeline()
PARAMETERS

None.

PURPOSE

Returns the pipeline both classifiers are fitted through, unfitted.

REQUIREMENTS

THE CLEANING IS THE FIRST STEP OF THE PIPELINE, not something done to the corpus before fitting. A model that must be handed pre-cleaned text is a model that will be handed raw text in service and quietly answer worse.
The cleaning step calls clean_messages of Week 5 Day 4.
Terms are weighted rather than merely counted, single words and pairs are both counted, a term appearing in fewer than the published number of messages is dropped, and no more than the published number of terms is kept.
The decision step is settled by the published seed.
Returned unfitted.
RETURNS

An unfitted pipeline.



FUNCTION: split_complaints

FUNCTION SIGNATURE

split_complaints(corpus, label_column)
PARAMETERS

corpus - DataFrame. The complaint corpus.

label_column - Text. Which label is being learned.

PURPOSE

Splits the corpus into messages to fit on and messages to score against.

REQUIREMENTS

STRATIFIED on whichever label is being learned, so each label keeps its share on both sides.
Settled by the published seed.
The RAW message text is split, not the cleaned text, because the pipeline cleans it.
RETURNS

Four objects: the fitting text, the held-out text, the fitting labels and the held-out labels.



FUNCTION: train_category_classifier

FUNCTION SIGNATURE

train_category_classifier(fitting_text, fitting_labels)
PARAMETERS

fitting_text - Series. The messages to fit on.

fitting_labels - Series. Their categories.

PURPOSE

Fits the classifier that says what a complaint is about.

REQUIREMENTS

Built through build_text_pipeline and then fitted.
BEATS ALWAYS NAMING THE COMMONEST CATEGORY. A classifier that cannot beat guessing has learned nothing, and that is the bar the day is judged against rather than a fixed score.
RETURNS

A fitted pipeline.



FUNCTION: train_urgency_classifier

FUNCTION SIGNATURE

train_urgency_classifier(fitting_text, fitting_labels)
PARAMETERS

fitting_text - Series. The messages to fit on.

fitting_labels - Series. Their urgencies.

PURPOSE

Fits the classifier that says how quickly a complaint must be answered.

REQUIREMENTS

As train_category_classifier, against the urgency label, and beating the commonest urgency.
RETURNS

A fitted pipeline.



FUNCTION: classify_message

FUNCTION SIGNATURE

classify_message(category_model, urgency_model, message)
PARAMETERS

category_model, urgency_model - Fitted pipelines.

message - Text. One complaint, raw.

PURPOSE

Returns the category and the urgency of one message.

REQUIREMENTS

The message is handed in raw. Both pipelines clean it themselves.
The category returned is one of the five the platform publishes and the urgency one of the three. Nothing else may come back.
RETURNS

A dictionary of two entries: category and urgency.



MAIN BLOCK

Fits both classifiers, saves both, writes their scores and prints them.



INPUT AND OUTPUT

INPUT

data/complaint_messages.csv - The 5,000 complaints, carrying both labels.



RUN COMMAND

python3 -m metermind.message_intelligence.complaint_classifier


CONSOLE OUTPUT

{'category': 0.938, 'urgency': 0.815}
Both move a little from one machine to another. Both beating the commonest label is what the day is judged on.



GENERATED FILES

artifacts/complaint_category.joblib - The fitted category classifier. Read by the triage of Week 7 Day 5.

artifacts/complaint_urgency.joblib - The fitted urgency classifier. Read by the triage of Week 7 Day 5 and the escalation of Week 6 Day 4.

output/complaint_scores.json - The two scores.



WEEK 6



============== WEEK 6 DAY 1 TASK =================

A complaint thread runs to a dozen turns and nobody reads all of them. Today the sentences that carry the thread are found by the attention of Week 5 Day 3, and nothing is invented.



MODULE: metermind/message_intelligence/thread_summary.py

Two published names, one error and five functions.



CONSTANTS FROM config/constants.py

SUMMARY_SENTENCE_COUNT - Integer. How many sentences a summary carries.

MESSAGE_THREADS_PATH, THREAD_SUMMARIES_PATH - Text.



PUBLISHED NAMES: SENTENCE_END_PATTERN, SHORTEST_SENTENCE_CHARACTERS

SENTENCE_END_PATTERN - Compiled pattern. Where one sentence ends and the next begins.

SHORTEST_SENTENCE_CHARACTERS - Integer. Below this a fragment is not a sentence.



CLASS: UnreadableThread

FUNCTION SIGNATURE

class UnreadableThread(Exception)
PURPOSE

Raised where a thread carries too little to summarise.

REQUIREMENTS

Adds nothing to the exception it inherits from. Raising it says the thread is the problem, not the code.
RETURNS

Not applicable.



FUNCTION: split_sentences

FUNCTION SIGNATURE

split_sentences(thread_text)
PARAMETERS

thread_text - Text. A whole thread, its turns already joined.

PURPOSE

Returns the sentences of a thread, discarding fragments.

REQUIREMENTS

The split is at sentence-ending punctuation followed by a space.
A fragment shorter than the published length is DROPPED. A thread carries salutations, reference numbers on their own line and one-word acknowledgements, and none of them is a sentence worth summarising with.
Every sentence kept is settled to single spaces on one line.
A thread with nothing long enough returns an empty list rather than raising; deciding what to do about that belongs to the caller.
RETURNS

A list of text.



FUNCTION: sentence_matrix

FUNCTION SIGNATURE

sentence_matrix(sentences)
PARAMETERS

sentences - List of text.

PURPOSE

Returns the sentences as numbers, one row each.

REQUIREMENTS

ONE ROW PER SENTENCE, whatever the vocabulary turns out to be.
The vocabulary is the words the thread itself uses, settled to lower case with trailing punctuation removed, so Meter and meter. are one word rather than three.
Each row counts how often that sentence uses each word.
The vocabulary is in a settled order, so the same thread produces the same matrix twice.
RETURNS

An array, one row per sentence.



FUNCTION: score_sentences

FUNCTION SIGNATURE

score_sentences(sentences)
PARAMETERS

sentences - List of text.

PURPOSE

Returns how much of the thread's attention each sentence draws.

REQUIREMENTS

A thread of fewer than two sentences raises UnreadableThread. Attention is a comparison, and one sentence has nothing to be compared with.
The scores come from attention_weights of Week 5 Day 3, with the sentences attending over themselves. The mechanism is not written again here.
ONE FINITE SCORE PER SENTENCE, and none of them empty.
A sentence the rest of the thread keeps returning to scores higher than one nothing refers to, which is what makes the summary the thread's own emphasis rather than its first few lines.
RETURNS

An array of scores, one per sentence.



FUNCTION: summarise_thread

FUNCTION SIGNATURE

summarise_thread(thread_text, sentence_count=None)
PARAMETERS

thread_text - Text. The whole thread.

sentence_count - Integer, optional. How many sentences to keep. Defaults to the published figure.

PURPOSE

Returns a summary made only of sentences the thread itself contains.

REQUIREMENTS

NOTHING IN THE SUMMARY IS INVENTED. Every sentence returned appears in the thread word for word. This is extractive summarising, and it is the whole reason no language model is involved.
A thread with no sentence long enough raises UnreadableThread saying so.
A thread with no more sentences than are wanted comes back whole rather than scored.
The sentences chosen are the highest scoring, but they are returned IN THE ORDER THE THREAD SAID THEM. A summary that reorders a conversation misreports it.
RETURNS

Text.



FUNCTION: write_thread_summaries

FUNCTION SIGNATURE

write_thread_summaries(threads_path, summaries_path)
PARAMETERS

threads_path - Text or path. The threads to summarise.

summaries_path - Text or path. Where the summaries are written.

PURPOSE

Summarises every thread and writes one row each.

REQUIREMENTS

The turns of a thread are gathered together and each is cleaned by clean_message of Week 5 Day 4 before they are joined.
A THREAD THAT CANNOT BE SUMMARISED STILL GETS A ROW, carrying why it could not. A missing row reads as a thread nobody looked at.
One row per thread, carrying the thread, how many turns it had, and the summary.
The parent folder is created if it is not there.
Reports how many threads were seen, how many were summarised and how many were not, and the three must add up.
RETURNS

A dictionary of three counts.



MAIN BLOCK

Summarises every thread in the corpus and prints the three counts.



INPUT AND OUTPUT

INPUT

data/message_threads.csv - 600 threads across 2,693 turns.



RUN COMMAND

python3 -m metermind.message_intelligence.thread_summary


CONSOLE OUTPUT

written: {'threads': 600, 'summarised': 600, 'not summarised': 0}


GENERATED FILES

output/thread_summaries.csv - One row per thread. Read by nobody else in the platform: the escalation of Week 6 Day 4 works from the corpus itself, because it needs each complaint's own age.



=============== WEEK 6 DAY 2 TASK =================

The first real language model. It is asked for a reading no counting can produce, its answers are cached so the same question is never paid for twice, and it is never allowed to fail quietly.



MODULE: metermind/message_intelligence/llm_client.py

Two errors and seven functions today. Week 8 Day 2 adds an eighth, the retry the assistant needs. Everything in Weeks 6 to 8 that speaks to a model speaks through this module.



CONSTANTS FROM config/constants.py

DEFAULT_LANGUAGE_MODEL - Text. The model asked where the environment names none.

LANGUAGE_MODEL_CACHE_PATH - Text. Where answers are kept.



CLASS: LanguageModelError

FUNCTION SIGNATURE

class LanguageModelError(Exception)
PURPOSE

The parent of everything that can go wrong with the model.

REQUIREMENTS

Adds nothing to the exception it inherits from.
RETURNS

Not applicable.



CLASS: ModelNotConfigured

FUNCTION SIGNATURE

class ModelNotConfigured(LanguageModelError)
PURPOSE

Raised where no key has been configured.

REQUIREMENTS

Inherits from LanguageModelError, so a caller catching the parent catches this too.
It is told apart from the parent by the retry of this day, because NO NUMBER OF ATTEMPTS SUPPLIES A MISSING KEY.
RETURNS

Not applicable.



FUNCTION: load_settings

FUNCTION SIGNATURE

load_settings()
PARAMETERS

None.

PURPOSE

Returns the key and the model name the platform is configured with.

REQUIREMENTS

The .env file is read into the environment first, so a key placed in the file counts and the caller need not export anything.
A missing or empty key raises ModelNotConfigured with a message naming the variable and saying where to put it.
The model name is taken from the environment where one is set, and the published default where none is.
RETURNS

A dictionary of two entries: api_key and model_name.



FUNCTION: cache_key

FUNCTION SIGNATURE

cache_key(model_name, prompt)
PARAMETERS

model_name - Text. Which model is being asked.

prompt - Text. What it is being asked.

PURPOSE

Returns the key one question against one model is cached under.

REQUIREMENTS

The same prompt against the same model gives the same key every time; ANY DIFFERENCE IN EITHER GIVES A DIFFERENT KEY. The model name is part of it because two models answer the same question differently.
The key is a SHA-256 digest rather than the prompt itself, so the cache file stays a sensible size and two callers asking the same thing land on the same key.
RETURNS

Text.



FUNCTION: read_cache

FUNCTION SIGNATURE

read_cache(cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

cache_path - Text or path, optional.

PURPOSE

Returns the cache, or an empty one where there is none yet.

REQUIREMENTS

No cache file yet is not an error; an empty cache is returned.
A cache file that cannot be read RAISES LanguageModelError rather than being silently treated as empty. A half-written cache quietly discarded means every question is paid for again, and nobody finds out until the bill arrives.
RETURNS

A dictionary.



FUNCTION: write_cache

FUNCTION SIGNATURE

write_cache(cache, cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

cache - Dictionary. The cache to write.

cache_path - Text or path, optional.

PURPOSE

Writes the cache and reports where it wrote it.

REQUIREMENTS

The parent folder is created if it is not there.
What is written is read back by read_cache unchanged.
RETURNS

A path.



FUNCTION: open_model_client

FUNCTION SIGNATURE

open_model_client(api_key)
PARAMETERS

api_key - Text. The key to open the client with.

PURPOSE

Returns a client for the language model.

REQUIREMENTS

The vendor package is imported INSIDE THIS FUNCTION, not at the top of the module. Every module in Weeks 6 to 8 imports this one, and a day that never asks the model must not pay for the vendor package to be loaded.
RETURNS

A client.



FUNCTION: ask_model

FUNCTION SIGNATURE

ask_model(prompt, cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

prompt - Text. What to ask.

cache_path - Text or path, optional.

PURPOSE

Returns the model's answer, from the cache where the same question has been asked before.

REQUIREMENTS

The cache is consulted first, and a hit is returned WITHOUT A CLIENT BEING OPENED AT ALL. A cached question must cost nothing, and must work with no key configured.
A miss asks the model and the answer is added to the cache before it is returned.
THE CLIENT MUST BE HELD FOR AS LONG AS THE CALL TAKES. A client built and used in one expression can be collected between the two, and the call fails saying the client has been closed.
A call that fails raises LanguageModelError carrying what went wrong. IT IS NEVER ANSWERED WITH A DEFAULT, A GUESS OR AN EMPTY STRING. A platform that invents an answer when the model is unreachable is worse than one that stops.
A model that answers with nothing at all is also an error.
RETURNS

Text, the model's answer.



FUNCTION: read_answer

FUNCTION SIGNATURE

read_answer(said, wanted_keys)
PARAMETERS

said - Text. What the model answered.

wanted_keys - Sequence of text. The keys the answer must carry.

PURPOSE

Reads a JSON object out of what the model said and checks it carries what was asked for.

REQUIREMENTS

A model told to answer with JSON often wraps it in a fenced block and often says a sentence before it. Both are handled; the object is found within what was said.
An answer carrying no object raises LanguageModelError quoting the beginning of what was said, so whoever reads the error can see what happened.
An answer that is not readable as JSON raises, carrying the reason.
An answer MISSING ANY WANTED KEY RAISES, NAMING THE MISSING KEYS. A caller must never receive a half-answer it then has to guess about.
RETURNS

A dictionary.



MAIN BLOCK

Prints how many answers the cache is holding.



INPUT AND OUTPUT

INPUT

.env - Must carry GEMINI_API_KEY from this day onwards. Without it, every day from here that asks the model refuses with a message saying where to put the key.



RUN COMMAND

python3 -m metermind.message_intelligence.llm_client


CONSOLE OUTPUT

cache holds: 4 answers
The count is whatever the cache is holding when it is asked, and is zero before anything has been asked.



GENERATED FILES

artifacts/llm_cache.json - Every answer the model has given, keyed by model and question.



=============== WEEK 6 DAY 3 TASK =============

A consumer quotes an account number and a meter serial. Today they are found in the text and checked against the register, and the two kinds of fault are told apart.



MODULE: metermind/message_intelligence/reference_extraction.py

Four published names and five functions.



CONSTANTS FROM config/constants.py

COMPLAINT_MESSAGES_PATH, CONNECTION_REGISTER_PATH, EXTRACTED_REFERENCES_PATH - Text.



PUBLISHED NAMES: ACCOUNT_NUMBER_PATTERN, METER_SERIAL_PATTERN, COMPLAINT_REFERENCE_PATTERN, EXTRACTED_REFERENCE_FIELDS

Three compiled patterns, one for each kind of reference, each matching only a whole reference and not a fragment inside a longer run of characters. EXTRACTED_REFERENCE_FIELDS - message_id, account_numbers, meter_serials, complaint_references, unknown_accounts and serials_on_another_account - is the six columns written.



FUNCTION: find_account_numbers

FUNCTION SIGNATURE

find_account_numbers(message)
PARAMETERS

message - Any. One message, which may not be text.

PURPOSE

Returns every account number the message quotes.

REQUIREMENTS

Only whole references match. An account number written as part of a longer run of characters is not an account number.
Each is returned once however many times it appears, and the order is settled so the same message gives the same answer twice.
A message quoting none returns an empty list, not nothing.
A value that is not text is turned into text rather than raising.
RETURNS

A list of text.



FUNCTION: find_meter_serials

FUNCTION SIGNATURE

find_meter_serials(message)
PARAMETERS

message - Any.

PURPOSE

Returns every meter serial the message quotes.

REQUIREMENTS

As find_account_numbers, against the serial pattern.
RETURNS

A list of text.



FUNCTION: find_complaint_references

FUNCTION SIGNATURE

find_complaint_references(message)
PARAMETERS

message - Any.

PURPOSE

Returns every complaint reference the message quotes.

REQUIREMENTS

As find_account_numbers, against the reference pattern.
All three kinds are found in one message where one message quotes all three.
RETURNS

A list of text.



FUNCTION: check_against_connection_register

FUNCTION SIGNATURE

check_against_connection_register(accounts, serials, known_accounts, serial_owner)
PARAMETERS

accounts - List of text. The account numbers quoted.

serials - List of text. The meter serials quoted.

known_accounts - Set. Every account on the register.

serial_owner - Dictionary. Each meter serial mapped to the account it stands against.

PURPOSE

Returns the two kinds of fault the quoted references reveal.

REQUIREMENTS

An account number the register has never heard of is one fault.
A SERIAL STANDING AGAINST A DIFFERENT ACCOUNT IS THE WORSE FAULT, and is reported separately. The first may be a typing mistake; the second is a meter on the wrong connection, which is either a wiring error or a theft, and the two must never be counted together.
A serial the register does not carry is neither fault. It is unknown, not misassigned, and saying otherwise would send somebody out on a guess.
A message quoting a serial but no account cannot have a mismatch, because there is nothing to mismatch against.
RETURNS

A dictionary of two entries: unknown_accounts and serials_on_another_account.



FUNCTION: extract_and_check

FUNCTION SIGNATURE

extract_and_check(messages_path, register_path, extracted_path)
PARAMETERS

messages_path - Text or path. The corpus.

register_path - Text or path. The connection register.

extracted_path - Text or path. Where the result is written.

PURPOSE

Extracts and checks every message, writes one row each, and reports how many faults were found.

REQUIREMENTS

The register is read ONCE and turned into what the check needs. Reading it for every message is twenty-five thousand rows read five thousand times.
ONE ROW PER MESSAGE, whether or not it quoted anything, carrying the six published columns.
Several references in one column are joined so the column can be split back apart.
The parent folder is created if it is not there.
Reports the messages seen and the faults found across both kinds.
RETURNS

A dictionary of two entries: messages and faults.



MAIN BLOCK

Extracts and checks the whole corpus and prints what it found.



INPUT AND OUTPUT

INPUT

data/complaint_messages.csv and data/connection_register.csv.



RUN COMMAND

python3 -m metermind.message_intelligence.reference_extraction


CONSOLE OUTPUT

{'messages': 5000, 'faults': 1116}


GENERATED FILES

output/extracted_references.csv - One row per message, in the six published columns.



=============== WEEK 6 DAY 4 TASK ===============

Five thousand messages run in one batch without one bad message stopping it, and the complaints a supervisor must see today are decided on three signals rather than one.



MODULE: metermind/message_intelligence/batch_pipeline.py

One published field list, one error and one function.



CONSTANTS FROM config/constants.py

BATCH_FAILURES_PATH - Text. Where the failures are written.

PUBLISHED NAME: BATCH_FAILURE_FIELDS

BATCH_FAILURE_FIELDS - Tuple of text. The two columns of the failure file: message_id and reason.



CLASS: MessageFailure

FUNCTION SIGNATURE

class MessageFailure(Exception)


CONSTRUCTOR: init

FUNCTION SIGNATURE

__init__(self, message_id, reason)
PARAMETERS

message_id - Text. The message that failed.

reason - Text. Why it failed.

PURPOSE

Carries which message failed and why, as an object rather than as a printed line.

REQUIREMENTS

The message and the reason are held as attributes as well as being put in the message, so a caller can read either without parsing a sentence.
RETURNS

Nothing. A constructor.



FUNCTION: run_batch

FUNCTION SIGNATURE

run_batch(messages, handle_one, failures_path=constants.BATCH_FAILURES_PATH)
PARAMETERS

messages - Sequence. The messages to run.

handle_one - Callable. What is done with each message.

failures_path - Text or path, optional. Where the failures are written.

PURPOSE

Runs every message through the handler, keeps going past the ones that fail, and writes down which failed.

REQUIREMENTS

ONE RESULT COMES BACK FOR EVERY MESSAGE, in the order supplied, whether it succeeded or failed. A batch of five thousand returning four thousand nine hundred results leaves the caller unable to say which is missing.
A message that fails is represented in the results by a MessageFailure carrying its own reason, and THE BATCH CARRIES ON. One malformed message must not cost the other four thousand nine hundred and ninety-nine.
The failures are written to a file with the two published columns and a header row. Where nothing failed, the file carries its header and no rows, which is the correct answer and not an empty file.
The parent folder is created if it is not there.
RETURNS

A list, one entry per message: whatever the handler returned, or a MessageFailure.



MAIN BLOCK

Runs two messages, one of which the handler cannot deal with, and prints what each came back as and where the failure was written.





MODULE: metermind/message_intelligence/escalation.py

Two published names and five functions.



CONSTANTS FROM config/constants.py

COMPLAINT_AGE_ESCALATION_DAYS - Integer. How long a complaint may wait before that alone is a signal.

ESCALATING_URGENCIES, ESCALATING_TONES - Tuples of text. Which urgency and which tone count as signals: emergency, and angry.

ESCALATION_SIGNALS_NEEDED - Integer. How many signals it takes.

TONE_READINGS, TONE_REPLY_KEYS - Tuples of text. The three tones the platform recognises, calm, frustrated and angry, and the two keys the model must answer with.

ESCALATION_SAMPLE_MESSAGES - Integer. How many messages the demonstration reads.

LANGUAGE_MODEL_CACHE_PATH, COMPLAINT_MESSAGES_PATH, COMPLAINT_URGENCY_MODEL_PATH, ESCALATIONS_PATH - Text.



PUBLISHED NAMES: TONE_PROMPT, ESCALATION_FIELDS

TONE_PROMPT - Text. What the model is asked, with a place for the complaint. It names the three tones it may answer with and requires a phrase from the complaint as evidence.

ESCALATION_FIELDS - Tuple of text. The six columns written: message_id, age_days, urgency, tone, escalate and signals.



FUNCTION: complaint_age_days

FUNCTION SIGNATURE

complaint_age_days(received_date, today=None)
PARAMETERS

received_date - Text. When the complaint arrived.

today - Date, optional. What day it is. Defaults to the real one.

PURPOSE

Returns how many days a complaint has been waiting.

REQUIREMENTS

The day may be supplied, so the behaviour can be checked without the answer changing tomorrow.
RETURNS

An integer.



FUNCTION: decide_escalation

FUNCTION SIGNATURE

decide_escalation(age_days, urgency, tone)
PARAMETERS

age_days - Integer. How long it has waited.

urgency - Text. What the classifier of Week 5 Day 5 read.

tone - Text. What the model read.

PURPOSE

Returns whether a complaint is escalated, and which signals said so.

REQUIREMENTS

Three signals are considered: it has waited too long, its urgency is one that escalates, or its tone is one that escalates.
A COMPLAINT ESCALATES ON THE PUBLISHED NUMBER OF SIGNALS, NOT ON ONE. Any one of the three alone is a complaint, and the platform would escalate half the corpus.
The signals that fired are returned alongside the decision, so a supervisor can see why, each named as published: waiting too long, urgency and tone.
Moving ANY ONE of the three signals must be able to change the decision. A signal that can never change the answer is a signal nobody needed to compute.
RETURNS

A dictionary of two entries: escalate and signals.



FUNCTION: read_tone

FUNCTION SIGNATURE

read_tone(message_text, cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

message_text - Text. The complaint.

cache_path - Text or path, optional.

PURPOSE

Asks the model how the complaint reads, and refuses an answer the platform cannot use.

REQUIREMENTS

The model is asked through ask_model, so the answer is cached.
The answer is read through read_answer against the published keys, so a half-answer is refused.
A TONE THE PLATFORM DOES NOT PUBLISH RAISES LanguageModelError NAMING IT. The model is instructed to answer with one of three words and is not trusted to have done so.
The reason is returned alongside the tone, because a tone with no evidence behind it is not something to escalate on.
NO TONE IS GUESSED FROM THE WORDS OF THE COMPLAINT. There is no keyword list and no fallback reading here: the model answers or the call fails.
RETURNS

A dictionary of two entries: tone and reason.



FUNCTION: escalate_one_message

FUNCTION SIGNATURE

escalate_one_message(message, urgency_model, today=None,
                     cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

message - Dictionary. One complaint.

urgency_model - A fitted classifier from Week 5 Day 5.

today - Date, optional.

cache_path - Text or path, optional.

PURPOSE

Gathers all three signals for one complaint and returns the decision with them.

REQUIREMENTS

The age comes from complaint_age_days, the urgency from the classifier, the tone from read_tone, and the decision from decide_escalation. None of the four is repeated here.
THE THREE SIGNALS ARE WRITTEN BESIDE THE DECISION, so a supervisor reading the file never has to ask why a complaint reached them.
RETURNS

A dictionary of the six published fields.



FUNCTION: write_escalations

FUNCTION SIGNATURE

write_escalations(messages, urgency_model, escalations_path, today=None,
                  cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

messages - Sequence. The complaints to decide.

urgency_model - A fitted classifier.

escalations_path - Text or path. Where the decisions are written.

today - Date, optional.

cache_path - Text or path, optional.

PURPOSE

Decides a batch of complaints, writes one row each, and reports the counts.

REQUIREMENTS

The batch is run through run_batch, so a complaint the model cannot read does not stop the rest.
One row per complaint decided, in the six published columns.
Reports how many were decided, how many failed and how many escalated, and the first two add back to the complaints handed in.
RETURNS

A dictionary of three counts: decided, failed and escalated.



MAIN BLOCK

Reads a sample of the corpus, decides each, writes the file and prints the counts.



INPUT AND OUTPUT

INPUT

data/complaint_messages.csv, artifacts/complaint_urgency.joblib from Week 5 Day 5, and a key in .env.



RUN COMMAND

python3 -m metermind.message_intelligence.batch_pipeline
python3 -m metermind.message_intelligence.escalation


CONSOLE OUTPUT

handled and returned: 240
MSG000002 failed, and the batch carried on: 'units'
what failed is written to: output/batch_failures.csv
{'decided': 20, 'failed': 0, 'escalated': 3}
A single failure in the second line is usually the model refusing one call rather than a fault in the platform; run it again and the retry, or the cached answer, closes it.



GENERATED FILES

output/batch_failures.csv - The messages a batch could not handle, with the reason.

output/escalations.csv - One row per complaint decided, carrying the three signals beside the decision.



============== WEEK 6 DAY 5 TASK ===============

The tariff orders come off the page and are cut into pieces that remember which order and which section they came from. Nothing is searched yet.



MODULE: metermind/retrieval/init.py

Package marker. Empty.



MODULE: metermind/retrieval/document_loader.py

One error and three functions.



CONSTANTS FROM config/constants.py

TARIFF_ORDERS_DIRECTORY, TARIFF_ORDERS_MANIFEST_PATH - Text.



CLASS: UnreadableOrder

FUNCTION SIGNATURE

class UnreadableOrder(Exception)
PURPOSE

Raised where an order cannot be read.

REQUIREMENTS

Adds nothing to the exception it inherits from.
RETURNS

Not applicable.



FUNCTION: read_pdf_text

FUNCTION SIGNATURE

read_pdf_text(pdf_path)
PARAMETERS

pdf_path - Text or path. The document to read.

PURPOSE

Returns the text of a tariff order.

REQUIREMENTS

A file that is not there raises UnreadableOrder naming the path.
A FILE THAT IS THERE BUT YIELDS NO TEXT ALSO RAISES, naming it. A scanned order and a missing order are both orders the platform cannot answer from, and returning an empty string would let one through silently into the store.
Every page is read and the pages are joined in order.
RETURNS

Text.



FUNCTION: read_manifest

FUNCTION SIGNATURE

read_manifest(manifest_path=constants.TARIFF_ORDERS_MANIFEST_PATH)
PARAMETERS

manifest_path - Text or path, optional.

PURPOSE

Returns the manifest.

REQUIREMENTS

Returned as it stands, so a caller reads the published fields rather than a reshaped copy.
RETURNS

A list of dictionaries.



FUNCTION: load_tariff_orders

FUNCTION SIGNATURE

load_tariff_orders(orders_directory=constants.TARIFF_ORDERS_DIRECTORY,
                   manifest_path=constants.TARIFF_ORDERS_MANIFEST_PATH)
PARAMETERS

orders_directory - Text or path, optional. Where the documents are.

manifest_path - Text or path, optional.

PURPOSE

Reads every order the manifest names and returns each with the metadata that dates it.

REQUIREMENTS

THE MANIFEST DECIDES WHAT IS LOADED. A document in the folder that the manifest does not name is not loaded, because the platform has no window for it and could not tell whether it was in force.
Each order comes back carrying its identifier, its title, its category, the window it was in force, its section headings and its text.
An order named in the manifest whose document cannot be read raises rather than being skipped.
RETURNS

A list of dictionaries, one per order.



MAIN BLOCK

Loads every order and prints how many were loaded and how much text they hold.





MODULE: metermind/retrieval/chunking.py

One published field list and three functions.



CONSTANTS FROM config/constants.py

CHUNK_CHARACTERS, CHUNK_OVERLAP_CHARACTERS - Integers. How long a piece is and how much of the previous one it repeats.

STORED_CHUNK_FIELDS - Tuple of text. The metadata every piece carries.

TARIFF_CHUNKS_PATH - Text.

PUBLISHED NAME: CHUNK_FIELDS

CHUNK_FIELDS - Tuple of text. The identifier chunk_id, the text, and the published metadata fields.



FUNCTION: split_into_chunks

FUNCTION SIGNATURE

split_into_chunks(text, size=constants.CHUNK_CHARACTERS,
                  overlap=constants.CHUNK_OVERLAP_CHARACTERS)
PARAMETERS

text - Text. One order.

size - Integer, optional. How long a piece is.

overlap - Integer, optional. How much of the previous piece each repeats.

PURPOSE

Cuts an order into overlapping pieces.

REQUIREMENTS

No piece is longer than the size asked for.
CONSECUTIVE PIECES OVERLAP BY THE AMOUNT ASKED FOR. A rate and the condition attached to it can fall either side of a cut, and the overlap is what stops the platform losing the pair.
An overlap not smaller than the size raises ValueError, because the cut would never advance and the function would not end. This one is a fault in how the function was called rather than in an order on file, so it is the language's own error and not UnreadableOrder.
A piece that is only whitespace is not kept.
RETURNS

A list of text.



FUNCTION: chunk_metadata

FUNCTION SIGNATURE

chunk_metadata(order, chunk_text, position)
PARAMETERS

order - Dictionary. The order this piece came from.

chunk_text - Text. The piece.

position - Integer. Where the piece sits in its order.

PURPOSE

Returns one piece with everything needed to find it and to date it.

REQUIREMENTS

The identifier carries the order and the position, so no two pieces in the platform share one and a piece can be traced back to where it came from.
The order, the title, the category and the window it was in force all travel with the piece. Week 7 Day 3 decides what is in force from these, and a piece that has lost them cannot be dated.
The section is the order's own heading where the piece contains one, and empty where it does not.
RETURNS

A dictionary carrying the published fields.



FUNCTION: write_chunks

FUNCTION SIGNATURE

write_chunks(orders, chunks_path=constants.TARIFF_CHUNKS_PATH)
PARAMETERS

orders - List of dictionaries. The orders to cut.

chunks_path - Text or path, optional.

PURPOSE

Cuts every order, writes the pieces, and reports what it produced.

REQUIREMENTS

NO TWO PIECES SHARE AN IDENTIFIER, across every order.
A piece that contains no heading of its own CARRIES THE HEADING OF THE PIECE BEFORE IT. A section runs across several pieces, and only the first of them contains the heading; leaving the rest unlabelled would make most of an order unattributable.
The parent folder is created if it is not there.
Reports the orders cut, the pieces produced, and how many pieces ended with no section at all, which is the figure that shows the carrying worked.
RETURNS

A dictionary of three counts.



MAIN BLOCK

Loads every order, cuts them all, writes the pieces and prints the three counts.



INPUT AND OUTPUT

INPUT

data/tariff_orders and data/tariff_orders_manifest.json.



RUN COMMAND

python3 -m metermind.retrieval.document_loader
python3 -m metermind.retrieval.chunking
CONSOLE OUTPUT

12 orders, 56819 characters of text
{'orders': 12, 'chunks': 84, 'without_a_section': 0}
No piece is left without a section, which is what the carrying above exists to achieve.



GENERATED FILES

processed_data/tariff_chunks.json - The 84 pieces with their metadata. Read by Week 7 Day 1.





WEEK 7



=============== WEEK 7 DAY 1 TASK ================

The pieces of Week 6 Day 5 go into a vector store and are searched by meaning rather than by the words they happen to use.



MODULE: metermind/retrieval/vector_store.py

Two published names, one error and four functions. Week 7 Day 3 adds the filtered search beside the plain one.

CONSTANTS FROM config/constants.py

EMBEDDING_MODEL_NAME - Text. The model that turns a piece of text into numbers.

VECTOR_DISTANCE_MEASURE - Text. How near two pieces are judged to be.

TARIFF_STORE_DIRECTORY, TARIFF_STORE_COLLECTION - Text. Where the store lives and what the collection inside it is called.

SEARCH_RESULT_COUNT - Integer. How many pieces a search returns.

STORED_CHUNK_FIELDS - Tuple of text. The metadata stored beside each piece.

TARIFF_CHUNKS_PATH - Text.



PUBLISHED NAMES: STORE_SETTINGS, SEARCH_RESULT_FIELDS

STORE_SETTINGS - Dictionary. How the store measures distance. THE MEASURE IS STATED RATHER THAN LEFT TO THE DEFAULT: two stores built with different measures return different neighbours for the same question, and a store that does not say which it used cannot be reasoned about.

SEARCH_RESULT_FIELDS - Tuple of text. What a search result carries: the piece, its text, how far away it was, and the published metadata.



CLASS: TariffStoreMissing

FUNCTION SIGNATURE

class TariffStoreMissing(Exception)
PURPOSE

Raised where the store has not been built.

REQUIREMENTS

Adds nothing to the exception it inherits from.
RETURNS

Not applicable.



FUNCTION: load_embedder

FUNCTION SIGNATURE

load_embedder(model_name=constants.EMBEDDING_MODEL_NAME)
PARAMETERS

model_name - Text, optional. Which model to load.

PURPOSE

Returns the model that turns text into numbers.

REQUIREMENTS

The published model is loaded where the caller names none.
THE SAME MODEL MUST BE USED TO BUILD THE STORE AND TO SEARCH IT. Numbers made by one model and compared against numbers made by another are not comparable, and the search would return neighbours that are not near anything.
RETURNS

An embedding model.



FUNCTION: build_tariff_store

FUNCTION SIGNATURE

build_tariff_store(chunks_path=constants.TARIFF_CHUNKS_PATH,
                   store_directory=constants.TARIFF_STORE_DIRECTORY, embedder=None)
PARAMETERS

chunks_path - Text or path, optional. The pieces to store.

store_directory - Text or path, optional. Where the store is kept.

embedder - An embedding model, optional. Loaded where none is supplied.

PURPOSE

Builds the store from the pieces and returns the collection.

REQUIREMENTS

ONE RECORD IS STORED FOR EVERY PIECE. Eighty-four pieces in, eighty-four records out.
The distance measure is declared on the collection from the published settings.
Each record carries the piece's text and its published metadata, so a search result can be dated and attributed without a second lookup.
A collection left from an earlier build is REMOVED FIRST. Building twice must leave the same store building once would, not two copies of every piece.
The store is written to disk rather than held in memory, so it survives the process that built it.
RETURNS

A collection.



FUNCTION: open_tariff_store

FUNCTION SIGNATURE

open_tariff_store(store_directory=constants.TARIFF_STORE_DIRECTORY)
PARAMETERS

store_directory - Text or path, optional.

PURPOSE

Opens a store that has already been built.

REQUIREMENTS

THE STORE IS OPENED, NOT REBUILT. Rebuilding on every open would re-embed every piece and make the assistant of Week 8 unusable.
No store at that place, or a store holding no collection of the published name, raises TariffStoreMissing saying which.
RETURNS

A collection.



FUNCTION: search_tariff

FUNCTION SIGNATURE

search_tariff(collection, question, embedder, result_count=constants.SEARCH_RESULT_COUNT)
PARAMETERS

collection - The store to search.

question - Text. What is being asked.

embedder - An embedding model. The one the store was built with.

result_count - Integer, optional. How many pieces to return.

PURPOSE

Returns the pieces nearest the question, across every order in the store.

REQUIREMENTS

THE RESULTS ARE ORDERED NEAREST FIRST, so a caller reading only the first is reading the best match.
Each result carries the published fields.
A question using the words of a piece finds that piece.
This search reaches EVERY order, including ones that had ceased to have effect. That is not an oversight: Week 7 Day 3 exists because of it, and the day cannot show what filtering buys unless the unfiltered search is genuinely unfiltered.
RETURNS

A list of dictionaries.



MAIN BLOCK

Builds the store, prints how many pieces it holds, and searches it for the fixed charge on a domestic connection, printing each result's distance, order and section.



INPUT AND OUTPUT

INPUT

processed_data/tariff_chunks.json - Written by Week 6 Day 5.



RUN COMMAND

python3 -m metermind.retrieval.vector_store
The first run downloads the embedding model, about 90 MB, and takes a minute or two. Every run after that is seconds.



CONSOLE OUTPUT

84 chunks stored
  0.538  FY2026-27-LT5     ENERGY CHARGE
  0.540  FY2024-25-LT5     ENERGY CHARGE
  0.545  FY2025-26-LT5     ENERGY CHARGE
  0.555  FY2025-26-LT1     ENERGY CHARGE
  0.556  FY2024-25-LT1     ENERGY CHARGE
Five orders reached for one domestic question, three of them for a category nobody asked about. That is the problem Week 7 Day 3 solves.



GENERATED FILES

database/tariff_store - The vector store, managed by the store library itself. Opened again by Week 7 Days 2 and 3 and by the search_tariff_order tool of Week 7 Day 4.



============== WEEK 7 DAY 2 TASK ==============

The model answers from what was retrieved and from nothing else, and every citation it gives must resolve to something it was actually handed.



MODULE: metermind/retrieval/grounded_answer.py

Three published names, one error and four functions.

CONSTANTS FROM config/constants.py

GROUNDED_ANSWER_KEYS - Tuple of text. The two keys the model must answer with.

UNANSWERABLE_REPLY - Text. What the model is told to say where the extracts do not answer the question.

LANGUAGE_MODEL_CACHE_PATH, RETRIEVAL_EVALUATION_SET_PATH, TARIFF_ANSWERS_PATH - Text.



PUBLISHED NAMES: CITATION_PATTERN, ANSWER_FIELDS, ANSWER_TEMPLATE

CITATION_PATTERN - Compiled pattern. How a citation is written in an answer.

ANSWER_FIELDS - Tuple of text. The six columns written: question_id, question, answer, citations, chunks_handed_over and refused_because.

ANSWER_TEMPLATE - Text. What the model is told. It instructs the model to use ONLY the extracts, to cite every extract it relies on and nothing it was not given, and to answer with the published unanswerable reply where the extracts do not answer the question.



CLASS: UngroundedAnswer

FUNCTION SIGNATURE

class UngroundedAnswer(Exception)
PURPOSE

Raised where an answer does not stand on what was retrieved.

REQUIREMENTS

Adds nothing to the exception it inherits from.
RETURNS

Not applicable.



FUNCTION: check_citations

FUNCTION SIGNATURE

check_citations(answer_text, chunks)
PARAMETERS

answer_text - Text. What the model answered.

chunks - List of dictionaries. The extracts it was handed.

PURPOSE

Returns the citations the answer makes, and refuses one that was never handed over.

REQUIREMENTS

A citation naming a piece that was not among the extracts raises UngroundedAnswer naming what was invented. AN ANSWER STANDING ON A SOURCE NOBODY SUPPLIED IS WORSE THAN NO ANSWER, because it reads as though it were checked.
An answer whose citations all resolve is accepted and its citations returned, each once, in a settled order.
RETURNS

A list of text.



FUNCTION: build_answer_prompt

FUNCTION SIGNATURE

build_answer_prompt(question, chunks)
PARAMETERS

question - Text. What is being asked.

chunks - List of dictionaries. The extracts retrieved.

PURPOSE

Returns what the model is asked, carrying every extract it may use.

REQUIREMENTS

NOTHING RETRIEVED MEANS NO ANSWER AT ALL. An empty list raises UngroundedAnswer rather than asking the model to answer from nothing, which is an invitation to invent.
Every extract handed in appears in the prompt, each with its identifier, its order, its section and the window that order was in force, so the model can say which rule it is quoting and when it applied.
NO EXTRACT APPEARS THAT WAS NOT HANDED IN.
RETURNS

Text.



FUNCTION: answer_from_chunks

FUNCTION SIGNATURE

answer_from_chunks(question, chunks, cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

question - Text.

chunks - List of dictionaries.

cache_path - Text or path, optional.

PURPOSE

Returns a grounded answer with its citations, or refuses.

REQUIREMENTS

The prompt is built by build_answer_prompt and the model asked through ask_model.
The answer is read through read_answer against the published keys.
THE CITATIONS ARE CHECKED TWICE: those written into the answer's text, and those listed in the answer's citation field. A model may invent in either place, and either raises.
What comes back carries the answer and the citations it rests on, each once.
RETURNS

A dictionary of two entries: answer and citations.



FUNCTION: write_answers

FUNCTION SIGNATURE

write_answers(questions, collection, embedder, answers_path,
              cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

questions - List of dictionaries. The questions to answer.

collection - The store to search.

embedder - An embedding model.

answers_path - Text or path. Where the answers are written.

cache_path - Text or path, optional.

PURPOSE

Answers a set of questions and writes one row each.

REQUIREMENTS

Each question is searched for and then answered from what was retrieved.
A QUESTION THAT COULD NOT BE ANSWERED STILL GETS A ROW, carrying why. A refusal is a result.
Each row carries what the answer stands on: the citations, and the pieces that were handed over. A reader must be able to see both what was offered and what was used.
Reports how many were asked, how many were answered and how many were refused, and the last two add back to the first.
RETURNS

A dictionary of three counts.



MAIN BLOCK

Answers the first five questions of the evaluation set and prints the counts.



INPUT AND OUTPUT

INPUT

data/retrieval_evaluation_set.json, the store from Week 7 Day 1, and a key in .env.



RUN COMMAND

python3 -m metermind.retrieval.grounded_answer


CONSOLE OUTPUT

{'questions': 5, 'answered': 5, 'refused': 0}
With no key the search still runs and only the answering refuses, which the written rows say.



GENERATED FILES

output/tariff_answers.csv - One row per question, carrying the answer, its citations and the pieces it was offered.



============== WEEK 7 DAY 3 TASK ==============

The same question has different answers in different billing periods. Today retrieval is narrowed to the order that was actually in force, and asking about a period no order covers is refused rather than answered from a dead order.



MODULE: metermind/retrieval/vector_store.py

Gains one function today, and search_tariff is edited to go through it.



FUNCTION: search_with_filter

FUNCTION SIGNATURE

search_with_filter(collection, question, embedder, conditions,
                   result_count=constants.SEARCH_RESULT_COUNT)
PARAMETERS

collection - The store to search.

question - Text.

embedder - An embedding model.

conditions - Dictionary or nothing. What the pieces must match.

result_count - Integer, optional.

PURPOSE

Returns the pieces nearest the question among those matching the conditions.

REQUIREMENTS

THE FILTER IS APPLIED BY THE STORE, NOT AFTER THE SEARCH. Retrieving the five nearest pieces and then discarding the ones that do not match leaves fewer than five, and sometimes none, from the order that was in force.
Conditions of nothing search everything, which is how search_tariff now behaves.
The results carry the published fields and are ordered nearest first.
RETURNS

A list of dictionaries.



FUNCTION: search_tariff

Edited today. It now calls search_with_filter with no conditions rather than querying the store itself, so there is one search in the module and one place a result is shaped.





MODULE: metermind/retrieval/filtered_search.py

One published field list, one error and three functions.



CONSTANTS FROM config/constants.py

SEARCH_RESULT_COUNT - Integer.

LANGUAGE_MODEL_CACHE_PATH, RETRIEVAL_EVALUATION_SET_PATH, FILTERED_ANSWERS_PATH - Text.

PUBLISHED NAME: FILTERED_ANSWER_FIELDS

FILTERED_ANSWER_FIELDS - Tuple of text. The eight columns written - question_id, question, consumer_category, billing_period, order_in_force, answer, citations and refused_because - which carry the order in force alongside the answer.



CLASS: NoOrderInForce

FUNCTION SIGNATURE

class NoOrderInForce(Exception)
PURPOSE

Raised where no order covered the period asked about.

REQUIREMENTS

Adds nothing to the exception it inherits from.
RETURNS

Not applicable.



FUNCTION: order_in_force

FUNCTION SIGNATURE

order_in_force(manifest, consumer_category, billing_period)
PARAMETERS

manifest - List of dictionaries. The published manifest.

consumer_category - Text. Whose schedule is asked about.

billing_period - Text. The cycle asked about.

PURPOSE

Returns the one order that governed that category in that period.

REQUIREMENTS

The order returned is the one whose window HOLDS the period, for that category. The windows tile without gap or overlap, so exactly one qualifies.
The same question in two different periods reaches two different orders, and that is the whole point of the day.
A PERIOD NO ORDER COVERS RAISES NoOrderInForce, saying why refusing is better than answering. Answering from an order that had ceased to have effect is not a near miss; it is a wrong rate quoted to a consumer with the authority of a published document behind it.
RETURNS

A dictionary, the order.



FUNCTION: filtered_search

FUNCTION SIGNATURE

filtered_search(collection, question, embedder, consumer_category, billing_period,
                manifest=None, result_count=constants.SEARCH_RESULT_COUNT)
PARAMETERS

collection - The store to search.

question - Text.

embedder - An embedding model.

consumer_category, billing_period - Text. What decides which order was in force.

manifest - List of dictionaries, optional. Read where none is supplied.

result_count - Integer, optional.

PURPOSE

Searches only the order that was in force.

REQUIREMENTS

The order is settled by order_in_force first, and the search is narrowed to it.
NO PIECE COMES BACK FROM AN ORDER THAT WAS NOT IN FORCE, and none from another consumer category.
A period no order covers raises rather than searching everything.
RETURNS

A list of dictionaries.



FUNCTION: write_filtered_answers

FUNCTION SIGNATURE

write_filtered_answers(questions, collection, embedder, answers_path, manifest=None,
                       cache_path=constants.LANGUAGE_MODEL_CACHE_PATH)
PARAMETERS

questions, collection, embedder, answers_path and cache_path - As write_answers of Week 7 Day 2.

manifest - List of dictionaries, optional. What each order covers, so each question can be narrowed to the one in force for it.

PURPOSE

Answers a set of questions from the order in force for each, and writes one row each.

REQUIREMENTS

Each question is answered from its own order in force, not from the store at large.
THE ORDER USED IS WRITTEN INTO THE ROW. An answer about a rate is only checkable if the reader can see which order it came from.
A question that could not be answered still gets a row carrying why.
Reports the same three counts as Week 7 Day 2.
RETURNS

A dictionary of three counts.



MAIN BLOCK

Shows the same question searched three ways - across every order, narrowed to the domestic order in force in a named period, and asked about a period no order covers - and then answers five questions with the filter on.



INPUT AND OUTPUT

INPUT

data/retrieval_evaluation_set.json, data/tariff_orders_manifest.json, the store from Week 7 Day 1, and a key in .env.



RUN COMMAND

python3 -m metermind.retrieval.filtered_search


CONSOLE OUTPUT

nearest, any order at all : ['FY2024-25-LT5', 'FY2025-26-AM-LT1', 'FY2025-26-AM-LT5', 'FY2025-26-LT5', 'FY2026-27-LT5']
nearest, domestic 2024-09 : ['FY2024-25-LT1']
asked about 2019-01       : no domestic order was in force in 2019-01; answering from an order that had ceased to have effect would be worse than not answering
five questions, filtered  : {'questions': 5, 'answered': 5, 'refused': 0}
The first three lines are printed one to a line and are shown wrapped above. One question, three answers: unfiltered reaches five orders, four of them for a category nobody asked about; filtered reaches exactly one; and a period no order covers is refused.

The first three lines need no key, because narrowing to the order in force is done before any model is asked. With no key configured the last line reads {'questions': 5, 'answered': 0, 'refused': 5} instead, and the written rows carry the reason against each.



GENERATED FILES

output/filtered_answers.csv - One row per question, carrying the order in force alongside the answer.



============== WEEK 7 DAY 4 TASK ==============

Four earlier days are wrapped as tools an assistant may call. Each declares what it takes, refuses a malformed argument before its body runs, and says what it is for.



MODULE: metermind/core/exceptions.py

Gains one error today.



CLASS: ToolError

FUNCTION SIGNATURE

class ToolError(MeterMindError)
PURPOSE

Raised where a tool cannot answer.

REQUIREMENTS

Inherits from MeterMindError and adds nothing to it.
RETURNS

Not applicable.





MODULE: metermind/assistant/init.py

Package marker. Empty.





MODULE: metermind/assistant/tools.py

One published name, five module-level settings, three argument models and four tools.

CONSTANTS FROM config/constants.py

CONSUMER_CATEGORIES - Tuple of text.

BILLING_PERIOD_PATTERN - Text. The shape a billing period must take.

CURRENCY_DECIMAL_PLACES - Integer.

READINGS_DATABASE_PATH, CHAMPION_MODEL_PATH, OPERATING_RULE_PATH, EXCEPTION_REPORT_PATH, TARIFF_STORE_DIRECTORY - Text. Each is held in a module-level name so a testcase can point the tools at what it built itself: readings_database_path, champion_model_path, operating_rule_path, exception_report_path and tariff_store_directory.



PUBLISHED NAMES: READING_TOOLS, opened_resources

READING_TOOLS - List. The four tools, and the only list the assistant of Week 8 is allowed to call from.

opened_resources - Dictionary, empty until the first call. Where the database, the champion, the rule, the report, the store and the embedding model are kept once opened, so the second call does not open them again. A testcase empties it to make the tools read what that testcase built.



CLASS: ReadingRequest

FUNCTION SIGNATURE

class ReadingRequest(BaseModel)
FIELDS

reading_identifier - Text, carrying a description of what it is.

PURPOSE

The arguments a tool that looks up one reading takes.

REQUIREMENTS

EVERY FIELD CARRIES A DESCRIPTION. The planner of Week 8 Day 1 is shown these names and descriptions, and a planner told only what a tool does but not what it takes guesses the argument names and every call fails validation before it reaches any data.
RETURNS

Not applicable.



CLASS: BillRequest

FUNCTION SIGNATURE

class BillRequest(BaseModel)
FIELDS

consumer_category - Text, one of the published categories.

units_consumed - Float, not below zero.

sanctioned_load_kw - Float, above zero.

PURPOSE

The arguments the billing tool takes.

REQUIREMENTS

The bounds are declared on the fields, so a malformed call is refused before the tool body runs.
Every field carries a description.


VALIDATOR: a_category_that_is_billed

FUNCTION SIGNATURE

a_category_that_is_billed(cls, given)
PARAMETERS

given - Text.

PURPOSE

Refuses a category the company does not bill.

REQUIREMENTS

A category outside the published three raises, NAMING THE THREE. The assistant is told what it may ask for next time rather than merely that it was wrong.
RETURNS

Text.



CLASS: TariffRequest

FUNCTION SIGNATURE

class TariffRequest(BaseModel)
FIELDS

question - Text. What to answer out of the order.

consumer_category - Text.

billing_period - Text, matching the published shape.

PURPOSE

The arguments the tariff tool takes.

REQUIREMENTS

The billing period must match the published shape, declared on the field.
Every field carries a description.


VALIDATOR: a_category_with_a_schedule

FUNCTION SIGNATURE

a_category_with_a_schedule(cls, given)
PARAMETERS

given - Text.

PURPOSE

Refuses a category with no published schedule.

REQUIREMENTS

As a_category_that_is_billed.
RETURNS

Text.



FUNCTION: look_up_reading

FUNCTION SIGNATURE

look_up_reading(reading_identifier)
PARAMETERS

reading_identifier - Text, validated by ReadingRequest.

PURPOSE

Returns one reading on file, with everything recorded against the cycle.

REQUIREMENTS

The reading is fetched from the database of Week 2 Day 2.
AN IDENTIFIER NOTHING IS STORED AGAINST RAISES ToolError NAMING IT. The database returns nothing for a stranger; the tool must turn that into a failure the assistant can report, because an assistant handed nothing will otherwise answer as though the reading were empty.
The tool declares what it is for in words, and that description is what the planner is shown.
RETURNS

A dictionary, the reading.



FUNCTION: calculate_bill

FUNCTION SIGNATURE

calculate_bill(consumer_category, units_consumed, sanctioned_load_kw)
PARAMETERS

consumer_category, units_consumed, sanctioned_load_kw - Validated by BillRequest, which is where each one's type and rule is stated.

PURPOSE

Returns what a billing cycle costs under the schedule in force.

REQUIREMENTS

THE ANSWER IS WEEK 1'S. The tool calls calculate_bill_amount and rounds; it does no arithmetic of its own. A tool that priced a cycle differently from the service would give the consumer two bills.
Its description says what it does AND WHAT IT DOES NOT: it says nothing about whether the reading behind the units is trustworthy.
RETURNS

A dictionary carrying the amount.



FUNCTION: predict_reading_exception

FUNCTION SIGNATURE

predict_reading_exception(reading_identifier)
PARAMETERS

reading_identifier - Text, validated by ReadingRequest.

PURPOSE

Returns which of the five classes a reading belongs to, and how often that answer is right.

REQUIREMENTS

The reading is fetched through look_up_reading, so an unknown identifier fails the same way here as there.
The reading is widened as Week 4 Day 3 widens it, and classified under the saved operating rule rather than by the model's unaided answer.
THE PRECISION IS READ OUT OF THE REPORT WRITTEN BY WEEK 5 DAY 2, not stated in this module. An assistant about to tell somebody their meter may have been tampered with must be able to say how often that call is right, and the figure must come from the measurement rather than from a number somebody typed.
The champion, the rule and the report are read once and kept.
RETURNS

A dictionary carrying the reading, the class and its precision.



FUNCTION: search_tariff_order

FUNCTION SIGNATURE

search_tariff_order(question, consumer_category, billing_period)
PARAMETERS

question, consumer_category, billing_period - Validated by TariffRequest, which is where each one's type and rule is stated.

PURPOSE

Returns what the order that was actually in force says.

REQUIREMENTS

The search goes through filtered_search of Week 7 Day 3, so ONLY THE ORDER IN FORCE IS REACHED.
A period no order covers raises ToolError carrying the reason, rather than falling back to an unfiltered search.
The store and the embedding model are opened once and kept.
Its description warns against answering a tariff question from memory, because the same question has different answers in different periods.
RETURNS

A list of dictionaries, the pieces retrieved.



MAIN BLOCK

Prints each tool with the argument names it takes.



INPUT AND OUTPUT

INPUT

The database of Week 2 Day 2, the champion and rule of Week 4 Day 4, the report of Week 5 Day 2, and the store of Week 7 Day 1.



RUN COMMAND

python3 -m metermind.assistant.tools


CONSOLE OUTPUT

look_up_reading            ['reading_identifier']
calculate_bill             ['consumer_category', 'sanctioned_load_kw', 'units_consumed']
predict_reading_exception  ['reading_identifier']
search_tariff_order        ['billing_period', 'consumer_category', 'question']


GENERATED FILES

None.



============= WEEK 7 DAY 5 TASK ===============

What travels between the nodes of a graph, and the first two nodes: the triage that reads the question and the runner that calls what a plan named.



MODULE: metermind/assistant/state.py

One published name, one state declaration and one function.



CONSTANTS FROM config/constants.py

None.

PUBLISHED NAME: ACCUMULATING_CHANNELS

ACCUMULATING_CHANNELS - Tuple of text. The two channels that ADD rather than replace.



CLASS: AssistantState

FUNCTION SIGNATURE

class AssistantState(TypedDict)
FIELDS

question, consumer_category, billing_period - Text. What the run was given.

category, urgency - Text. What the triage read.

plan - Text. What the planner asked for.

answer, refusal - Text. What the run ended with, and why it stopped without answering.

finished - Boolean.

steps, tool_calls - List. The two channels that accumulate. Each node appends one word to steps, and the word is the name that node is registered under in the graph of Week 8 Day 2: triage, plan, tools, draft, critique, gate and respond.

PURPOSE

Declares every channel that travels between the nodes of the graph.

REQUIREMENTS

EVERY CHANNEL IS DECLARED, whether or not a given run uses it. A node returning a channel the state never declared is silently discarded. The channels the later nodes will write - category, urgency, answer, refusal, finished - are declared here, on the day the state is written, not on the day each node arrives.
EXACTLY TWO CHANNELS ACCUMULATE: the steps taken and the tools called. Every other channel is replaced by whichever node last wrote it. Accumulating an answer would concatenate every reply the run produced; replacing the steps would lose the trail an inspector needs.
The state is widened twice in Week 8, as the nodes that need the extra channels are written. Nothing declared today is removed.
RETURNS

Not applicable.



FUNCTION: new_assistant_state

FUNCTION SIGNATURE

new_assistant_state(question, consumer_category="domestic", billing_period="")
PARAMETERS

question - Text. What is being asked.

consumer_category - Text, optional.

billing_period - Text, optional.

PURPOSE

Returns a state at the start of a run.

REQUIREMENTS

THE QUESTION IS THE ONE THING A NEW RUN IS GIVEN. Every other channel starts empty, both accumulating channels start as empty lists, and the run starts unfinished.
A run that started finished would never do anything, and a run whose steps started non-empty would report work nobody did.
RETURNS

A dictionary carrying every declared channel.



MAIN BLOCK

Prints every channel the state declares, and a new state.





MODULE: metermind/assistant/nodes.py

Three published names and one node today. The tool runner arrives on Week 8 Day 1 and the approval gate on Week 8 Day 2.



CONSTANTS FROM config/constants.py

COMPLAINT_CATEGORY_MODEL_PATH, COMPLAINT_URGENCY_MODEL_PATH - Text, each held in a module-level name so a testcase can point the node at classifiers it fitted itself: category_model_path and urgency_model_path.



PUBLISHED NAME: loaded_classifiers

loaded_classifiers - Dictionary, empty until the first question. Where the two classifiers are kept once read, so the second question does not read them off disk again. A testcase empties it to make the node read the classifiers that testcase fitted.



FUNCTION: triage_the_question

FUNCTION SIGNATURE

triage_the_question(state)
PARAMETERS

state - The run so far.

PURPOSE

Reads what the question is about and how quickly it must be answered, and refuses a question that is not one.

REQUIREMENTS

A QUESTION THAT IS EMPTY OR ONLY WHITESPACE IS REFUSED, WITH A REASON, AND THE RUN IS FINISHED. It does not raise; the graph must be able to route a refusal to the end like any other outcome.
The category and the urgency come from the classifiers of Week 5 Day 5. There is no keyword list and no fallback reading in this module.
Classifiers that are not on file raise ToolError naming where they were looked for.
The classifiers are loaded once and kept.
The category named is one the classifier publishes and the urgency one the service publishes.
The node returns ONLY THE CHANNELS IT CHANGED, and records that it ran.
RETURNS

A dictionary of channels to merge into the state.



MAIN BLOCK

Triages three questions - an ordinary one, an urgent one and an empty one - and prints what each was read as.



INPUT AND OUTPUT

INPUT

artifacts/complaint_category.joblib and artifacts/complaint_urgency.joblib from Week 5 Day 5.



RUN COMMAND

python3 -m metermind.assistant.state
python3 -m metermind.assistant.nodes


CONSOLE OUTPUT

['answer', 'billing_period', 'category', 'consumer_category', 'finished', 'plan', 'question', 'refusal', 'steps', 'tool_calls', 'urgency']
{'question': 'Why is my bill so high this month?', 'consumer_category': 'domestic', 'billing_period': '', 'category': '', 'urgency': '', 'plan': '', 'answer': '', 'refusal': '', 'finished': False, 'steps': [], 'tool_calls': []}
'Why is my bill for June three times the usual amount'   -> {'category': 'high_bill', 'urgency': 'routine', 'steps': ['triage']}
'There has been no supply in our street since last ev'   -> {'category': 'no_supply', 'urgency': 'priority', 'steps': ['triage']}
''                                                       -> {'refusal': 'nothing was asked', 'finished': True, 'steps': ['triage']}
The first two lines are printed one to a line and are shown wrapped above.



GENERATED FILES

None.



============== WEEK 8 DAY 1 TASK ==============

Two agents and the ordinary code between them: one that chooses which tools to call and says why, one that drafts the reply from what came back, and a plain node that dispatches what was chosen.



MODULE: metermind/assistant/agents.py

Seven published names and three functions. The critic and the responder arrive on Week 8 Day 2.



CONSTANTS FROM config/constants.py

LANGUAGE_MODEL_CACHE_PATH - Text, held in a module-level name, language_model_cache_path, so a testcase can point the agents at a cache of its own.

ASSISTANT_TOOL_ROUNDS - Integer. The most steps a plan may hold.



PUBLISHED NAMES

PLACEHOLDER_PATTERN - A compiled pattern that finds the placeholders in a prompt template.

PLANNER_KEYS - Tuple of text. The keys the planner's reply must carry.

RESOLVER_KEYS - Tuple of text. The keys the resolver's reply must carry.

TOOL_CATALOGUE - Dictionary. Built from READING_TOOLS of Week 7 Day 4, keyed by tool name. Each entry carries two keys: does, the description the tool itself publishes, and arguments, a mapping of each argument name that tool takes to what that argument is for.

PLANNER_PROMPT - Text. The template the planner is asked with.

RESOLVER_PROMPT - Text. The template the resolver is asked with.

WHAT THE CATALOGUE MUST CARRY

TOOL_CATALOGUE is not written by hand. It is read off the tools themselves, so that a tool renamed, described differently or given a different argument is offered to the planner exactly as it now stands. A catalogue that names a tool's arguments as anything other than what its schema declares produces plans that fail validation on every single call, and produces them silently: the model does as it was told, the tool refuses, and the run reaches the resolver with nothing.

THE TWO PROMPTS

Each prompt is a template holding named placeholders and is written as one published name, not built inside the function that uses it, so that a testcase can read what the agents are told without calling a model.

PLANNER_PROMPT must carry these placeholders and no others: catalogue, rounds, question, category, urgency, consumer_category, billing_period. It must instruct the model to reply with a JSON object and nothing else, holding plan - a list of at most rounds steps, each an object with tool and arguments - and reason. It must forbid naming any tool outside the catalogue, require the exact argument names listed against each tool, direct the model to leave a step out rather than guess an argument it cannot fill, and allow an empty plan where no tool is needed.

RESOLVER_PROMPT must carry these placeholders and no others: question and tool_calls. It must confine the draft to what the tools returned, forbid working out any figure the tools did not return, and require the model to say plainly where the tools did not answer the question rather than fill the gap. It must instruct the model to reply with a JSON object and nothing else, holding draft and reason.



FUNCTION: build_agent_prompt

FUNCTION SIGNATURE

build_agent_prompt(template, filling)
PARAMETERS

template - Text. A prompt template carrying placeholders.

filling - Dictionary. A value for each placeholder.

PURPOSE

Fills a prompt template, and refuses one that would go to a model half written.

REQUIREMENTS

A TEMPLATE WITH A PLACEHOLDER NOTHING WAS SUPPLIED FOR RAISES LanguageModelError NAMING WHAT IS MISSING. It does not fill what it can and send the rest. A model asked a half-written question answers a question nobody asked, and answers it confidently.
Every one of the four agents builds its prompt through this one function. A prompt assembled any other way is not checked.
RETURNS

Text, the filled prompt.



FUNCTION: plan_tools

FUNCTION SIGNATURE

plan_tools(state, cache_path=None)
PARAMETERS

state - The run so far.

cache_path - Text or path, optional. Where the cached model replies are kept.

PURPOSE

Asks the model which tools to call, and in what order, to answer the question.

REQUIREMENTS

THE PLAN COMES FROM THE MODEL AND FROM NOWHERE ELSE. There is no keyword rule, no default plan and no fallback anywhere in this function. A question the model cannot plan for is a question this assistant does not answer.
The model is offered TOOL_CATALOGUE and the ceiling of ASSISTANT_TOOL_ROUNDS, together with the question, what the triage read, and the connection the question is about.
The reply is read through the published reader against PLANNER_KEYS.
A PLAN THAT IS NOT A LIST OF STEPS RAISES LanguageModelError SAYING WHAT CAME BACK INSTEAD. A single step returned bare, or a sentence describing a plan, is not a plan.
The node returns only the channels it changed, and records that it ran.
RETURNS

A dictionary of channels to merge into the state.



FUNCTION: draft_answer

FUNCTION SIGNATURE

draft_answer(state, cache_path=None)
PARAMETERS

state - The run so far, carrying what the tools returned.

cache_path - Text or path, optional.

PURPOSE

Drafts the reply from what the tools returned.

REQUIREMENTS

THE DRAFT RESTS ON THE TOOL RESULTS AND ON NOTHING ELSE. The resolver is handed the question and the record of the calls, and is told in the prompt that anything it knows from elsewhere is not to be used.
The reply is read through the published reader against RESOLVER_KEYS, and the draft is carried as text.
The node returns only the channels it changed, and records that it ran.
RETURNS

A dictionary of channels to merge into the state.



MAIN BLOCK

Prints what each agent answers with and what it is told, the tools the planner may name with the argument names each one takes, and a note that the resolver sees only what the tools returned.





MODULE: metermind/assistant/nodes.py

Gains one node today. The approval gate arrives on Week 8 Day 2.



CONSTANTS FROM config/constants.py

None today.



FUNCTION: run_tools

FUNCTION SIGNATURE

run_tools(state)
PARAMETERS

state - The run so far, carrying a plan.

PURPOSE

Calls the tools the plan named, in the order it named them, and records what each returned.

REQUIREMENTS

A PLAN NAMING A TOOL THAT DOES NOT EXIST IS REFUSED BEFORE ANYTHING RUNS. Not the tools up to the bad one and then a failure: nothing at all. The refusal names what was asked for, carries a reason and finishes the run. A plan that named something imaginary cannot be trusted about the rest either.
The tools that do exist are called in the order the plan named them.
A TOOL THAT FAILS IS RECORDED WITH ITS ERROR AND THE RUN CARRIES ON. The resolver is told what came back, including what did not, and must not be left to guess why a result is absent.
Every call is recorded with the tool, the arguments it was given and either its result or its error, so an inspector can see exactly what the assistant did.
Only tools in the published list may be called. Nothing is imported here that the tools do not already reach.
The node returns only the channels it changed, and records that it ran.
RETURNS

A dictionary of channels to merge into the state.



MAIN BLOCK

Unchanged today.





MODULE: metermind/assistant/state.py

Edited today - no new top-level names. The state gains the channel the resolver writes, and the channel the planner writes is widened.



CONSTANTS FROM config/constants.py

None.

WHAT CHANGES

plan is declared as a list, not text. A plan is a list of steps, and the two functions that write and read it both treat it as one.
draft is added, as text. It carries what the resolver wrote, before anybody has checked it.
Every channel declared on Week 7 Day 5 stays declared, and the two accumulating channels are unchanged.


INPUT AND OUTPUT

INPUT

artifacts/complaint_category.joblib and artifacts/complaint_urgency.joblib from Week 5 Day 5, for the triage the nodes module still demonstrates. The agents module reads nothing from disk.



RUN COMMAND

python3 -m metermind.assistant.agents
python3 -m metermind.assistant.state


CONSOLE OUTPUT

planner    answers with ('plan', 'reason')       and is told ['catalogue', 'rounds', 'question', 'category', 'urgency', 'consumer_category', 'billing_period']
resolver   answers with ('draft', 'reason')      and is told ['question', 'tool_calls']

the planner may name these 4 tools and no others, and is given the argument names each one takes:
   look_up_reading            Find one reading on file by its identifier: the meter, the account,
                              the dates, the units and everything recorded against the cycle.
                              takes ['reading_identifier']
   calculate_bill             Work out what a billing cycle costs under the schedule in force:
                              the slab-by-slab energy charge, the fixed charge on the sanctioned
                              load, the electricity duty and the rebate.
                              takes ['consumer_category', 'sanctioned_load_kw', 'units_consumed']
   predict_reading_exception  Say which of the five exception classes a reading on file belongs
                              to, and how often that answer is right.
                              takes ['reading_identifier']
   search_tariff_order        Find what the tariff order that was actually in force for that
                              consumer category in that billing period says.
                              takes ['billing_period', 'consumer_category', 'question']

the resolver is handed what the tools returned, and nothing else
Each tool's description is printed on one line and is shown wrapped above; what is printed is the description the tool itself publishes, up to its first full stop. Then:

['answer', 'billing_period', 'category', 'consumer_category', 'draft', 'finished', 'plan', 'question', 'refusal', 'steps', 'tool_calls', 'urgency']
{'question': 'Why is my bill so high this month?', 'consumer_category': 'domestic', 'billing_period': '', 'category': '', 'urgency': '', 'plan': [], 'draft': '', 'answer': '', 'refusal': '', 'finished': False, 'steps': [], 'tool_calls': []}
The second line is printed on one line and is shown wrapped above.



GENERATED FILES

None.



=============== WEEK 8 DAY 2 TASK ==============

The last two agents, the gate a run stops at, the graph that wires all seven nodes together, and the retry the four agents ask through.



MODULE: metermind/message_intelligence/llm_client.py

Gains one function today.



CONSTANTS FROM config/constants.py

MODEL_RETRY_ATTEMPTS - Integer. How many times a call is tried.

MODEL_RETRY_SECONDS - Float. The first wait.



FUNCTION: ask_model_with_retry

FUNCTION SIGNATURE

ask_model_with_retry(prompt, cache_path=constants.LANGUAGE_MODEL_CACHE_PATH,
                     attempts=constants.MODEL_RETRY_ATTEMPTS,
                     pause_seconds=constants.MODEL_RETRY_SECONDS, waits=None)
PARAMETERS

prompt - Text. What to ask.

cache_path - Text or path, optional.

attempts - Integer, optional. How many times to try.

pause_seconds - Float, optional. The first wait.

waits - List, optional. Where the waits are recorded instead of being taken, so the behaviour can be checked without anybody waiting.

PURPOSE

Asks the model, trying again after a failure, and giving up rather than trying for ever.

REQUIREMENTS

EACH WAIT IS LONGER THAN THE ONE BEFORE IT. A service refusing because it is busy is not helped by being asked again immediately.
ModelNotConfigured IS RE-RAISED AT ONCE AND NEVER RETRIED. Trying three times for a key that is not there wastes the caller's time and tells them nothing new.
After the last attempt the failure is raised rather than swallowed. Nothing is invented in place of an answer that never came.
Where a list is supplied for the waits, the waits are recorded in it and not taken.
The call itself goes through the published asker of Week 6 Day 2, so the cache is still read and written exactly as before.
RETURNS

Text, the model's answer.



MAIN BLOCK

Unchanged today.





MODULE: metermind/assistant/agents.py

Four more published names and two more functions. The two agents already written are edited to ask through the retry.



CONSTANTS FROM config/constants.py

None today.



PUBLISHED NAMES

CRITIC_KEYS - Tuple of text. The keys the critic's reply must carry.

RESPONDER_KEYS - Tuple of text. The keys the responder's reply must carry.

CRITIC_PROMPT - Text. The template the critic is asked with.

RESPONDER_PROMPT - Text. The template the responder is asked with.

THE TWO PROMPTS

CRITIC_PROMPT must carry these placeholders and no others: question, tool_calls and draft. It must state that the critic may only object - that it may not rewrite the draft and may not answer the question itself. It must name what is worth objecting to: a figure the tools did not return, a statement contradicting what they did return, and an accusation against the consumer that the tools did not establish. It must instruct the model to reply with a JSON object and nothing else, holding veto - true or false - and reason.

RESPONDER_PROMPT must carry these placeholders and no others: question and draft. It must confine the reply to what the draft says, in plain language, without jargon and without any figure the draft does not carry. It must instruct the model to reply with a JSON object and nothing else, holding reply and reason.



FUNCTION: critique_draft

FUNCTION SIGNATURE

critique_draft(state, cache_path=None)
PARAMETERS

state - The run so far, carrying a draft and what the tools returned.

cache_path - Text or path, optional.

PURPOSE

Checks a draft against what the tools returned, and objects where the two do not agree.

REQUIREMENTS

THE CRITIC WRITES NO ANSWER AND NO DRAFT. It returns an objection or it returns nothing to object to. A critic permitted to rewrite is a second author, and the run then has two drafts and no reviewer.
The reply is read through the published reader against CRITIC_KEYS.
AN OBJECTION IS CARRIED AS THE REASON THE MODEL GAVE, NOT AS A FLAG. A run held with no reason cannot be worked by the inspector it was held for.
Where the model does not object, the objection channel is left empty.
The node returns only the channels it changed, and records that it ran.
RETURNS

A dictionary of channels to merge into the state.



FUNCTION: write_response

FUNCTION SIGNATURE

write_response(state, cache_path=None)
PARAMETERS

state - The run so far, carrying a draft.

cache_path - Text or path, optional.

PURPOSE

Writes the reply the consumer reads.

REQUIREMENTS

The responder is handed the question and the draft, and nothing else. It is not handed the tool results, because it is not permitted to add anything the draft does not carry.
The reply is read through the published reader against RESPONDER_KEYS, and is carried as text.
THIS NODE FINISHES THE RUN. It is the last node of the flow, and the only node that finishes a run that was answered.
The node returns only the channels it changed, and records that it ran.
RETURNS

A dictionary of channels to merge into the state.

WHAT CHANGES IN THE TWO AGENTS ALREADY WRITTEN

plan_tools and draft_answer are edited to ask through ask_model_with_retry rather than the plain asker. Nothing else about either changes. All four agents ask the model the same way, so one busy service does not fail one agent and retry another.



MAIN BLOCK

Prints what each of the four agents answers with and what it is told, the tools the planner may name with the argument names each one takes, and the responder's prompt filled with a question and a draft.





MODULE: metermind/assistant/nodes.py

Gains the last node today.



CONSTANTS FROM config/constants.py

HELD_EXCEPTION_CLASSES - Tuple of text. The exception classes that carry a legal consequence for the consumer.

HELD_FOR_A_PERSON_REPLY - Text. What the consumer is told while a person looks at it.



FUNCTION: approval_gate

FUNCTION SIGNATURE

approval_gate(state)
PARAMETERS

state - The run so far, carrying a draft, an objection or neither, and what the tools returned.

PURPOSE

Decides whether the reply may go to the consumer, or whether a person must look at it first.

REQUIREMENTS

THE GATE NEVER READS THE DRAFT'S WORDING. It holds on what the run established, not on how the reply is phrased. A gate that scanned the text for alarming words would hold a careful answer and pass a careless one.
A RUN WHOSE TOOLS READ THE CONNECTION AS ONE OF THE HELD CLASSES IS HELD. Those two of the five exception classes carry a legal consequence for the consumer, and no model may put such a reading to them without a person confirming it. The other three do not hold the run: holding every reading is the same as holding none.
A DRAFT THE CRITIC OBJECTED TO IS HELD, CARRYING THE OBJECTION. It is not dropped in silence.
A RUN THAT DRAFTED NOTHING - EMPTY OR ONLY WHITESPACE - IS HELD. Sending nothing without saying so is worse than waiting.
Where more than one of these tripped, the hold names all of them, so an inspector reads the whole reason at once.
A HELD RUN STILL TELLS THE CONSUMER SOMETHING. The published reply goes back as the answer while the hold carries the reason for the inspector. The consumer is not left with silence, and is not shown the reason either.
An ordinary run is held for nothing and passes straight through.
The node returns only the channels it changed, and records that it ran, held or not.
RETURNS

A dictionary of channels to merge into the state.



MAIN BLOCK

Unchanged today.





MODULE: metermind/assistant/state.py

Edited today - no new top-level names. The state gains the two channels the gate reads and writes.



CONSTANTS FROM config/constants.py

None.

WHAT CHANGES

veto is added, as text. It carries the critic's objection, or is empty where there was none.
held is added, as text. It carries why a run is waiting for a person, or is empty where it is not.
Every channel declared before stays declared, and the two accumulating channels are unchanged.


MODULE: metermind/assistant/graph.py

Two published names and three functions. This is the module that wires the seven nodes into one flow.



CONSTANTS FROM config/constants.py

None.



PUBLISHED NAMES

CARRY_ON - Text. The one route that is not the end.

ASSISTANT_NODES - Tuple of pairs. Each pair is the name a node is registered under and the function that runs it, in the order the flow runs them: triage, plan, tools, draft, critique, gate, respond.



FUNCTION: worth_answering

FUNCTION SIGNATURE

worth_answering(state)
PARAMETERS

state - The run so far.

PURPOSE

Decides, after the triage, whether there is a question worth going on with.

REQUIREMENTS

Returns the end where the run is finished or carries a refusal, and CARRY_ON otherwise.
IT DECIDES ON THE STATE AND NOT ON THE QUESTION. It does not re-read the question, and it does not call anything. A router that did work would do it twice, once here and once in the node it routes to.
RETURNS

Text: either CARRY_ON or the end.



FUNCTION: still_going

FUNCTION SIGNATURE

still_going(state)
PARAMETERS

state - The run so far.

PURPOSE

Decides, at each of the three later branches, whether the run continues.

REQUIREMENTS

Returns the end where the run is finished or carries a refusal, and CARRY_ON otherwise.
IT IS A SEPARATE NAME FROM THE ROUTER AFTER THE TRIAGE, AND IS WIRED AT THREE DIFFERENT BRANCHES. The two ask the same question of the state today; they are named apart because they are asked at different points of the flow, and a change to one of those points must not silently change the other.
RETURNS

Text: either CARRY_ON or the end.



FUNCTION: build_assistant_graph

FUNCTION SIGNATURE

build_assistant_graph()
PARAMETERS

None.

PURPOSE

Builds the graph: every node registered, every edge wired, and the four places a run may leave early.

REQUIREMENTS

The graph is built over the published state, so every node reads and writes the declared channels.
EVERY NODE IN ASSISTANT_NODES IS REGISTERED AND NOTHING ELSE IS. A node declared and not wired never runs; a node wired and not declared cannot be found by anyone reading the flow.
The flow enters at the triage.
THE FOUR BRANCHES ARE CONDITIONAL AND THE THREE OTHERS ARE NOT. After the triage, after the tools, after the critique and after the gate the run may leave for the end. From the plan to the tools, from the draft to the critique, and from the responder to the end, it may not.
The graph is returned uncompiled. Compiling it, and against what, is decided by the caller.
RETURNS

The assembled graph.



MAIN BLOCK

Prints every edge of the compiled flow, marking the ones that are only taken while the run is still going, and what each router returns for an ordinary run, a stopped run and a refused run.



INPUT AND OUTPUT

INPUT

None. No module written today reads a file.



RUN COMMAND

python3 -m metermind.assistant.graph


CONSOLE OUTPUT

the flow, and where it can leave early:
   __start__    -> triage      
   critique     -> __end__     
   critique     -> gate          only when the run is still going
   draft        -> critique    
   gate         -> __end__     
   gate         -> respond       only when the run is still going
   plan         -> tools       
   tools        -> __end__     
   tools        -> draft         only when the run is still going
   triage       -> __end__     
   triage       -> plan          only when the run is still going
   respond      -> __end__     
   an ordinary run          worth_answering: carry on   still_going: carry on
   a run that has stopped   worth_answering: __end__    still_going: __end__
   a run that was refused   worth_answering: __end__    still_going: __end__
The edges are listed in the order the graph holds them, which is not the order the flow runs them.



GENERATED FILES

None.



============= WEEK 8 DAY 3 TASK =============

The graph compiled against a saver so a held run can be picked up where it stopped, and the whole assistant behind one authenticated door.



MODULE: metermind/assistant/workflow.py

One published name, one exception and three functions.



CONSTANTS FROM config/constants.py

ASSISTANT_THREADS_PATH - Text. Where the runs are written down.



PUBLISHED NAME: ASSISTANT_OUTCOME_FIELDS

ASSISTANT_OUTCOME_FIELDS - Tuple of text. Exactly what a finished run comes back as: thread_id, answer, held, refusal, category, urgency, steps and tools_called.



CLASS: NoSuchThread

FUNCTION SIGNATURE

class NoSuchThread(MeterMindError)
PURPOSE

Raised where a thread is asked about that nobody started, or that is not waiting for anybody.

REQUIREMENTS

It inherits from the project's own base exception of Week 1 Day 3, so a caller catching that catches this.
It carries no behaviour of its own.
RETURNS

Not applicable.



FUNCTION: open_saved_graph

FUNCTION SIGNATURE

open_saved_graph(threads_path=constants.ASSISTANT_THREADS_PATH)
PARAMETERS

threads_path - Text or path, optional. The file the runs are written to.

PURPOSE

Compiles the graph against a saver, and stops it at the one node a person may need to reach first.

REQUIREMENTS

THE RUN IS WRITTEN DOWN, NOT HELD IN MEMORY. A run held in a running process is lost when the process restarts, and the consumer waiting on it has no way to be told.
The directory the file sits in is created if it is not there.
The connection is opened so that it may be used from more than one thread, because the service that will hold this graph serves more than one request at a time.
THE COMPILED GRAPH STOPS BEFORE THE NODE THAT WRITES THE CONSUMER'S REPLY. That is the last point at which a held run can still be caught, and stopping there is what makes releasing one possible at all.
RETURNS

The compiled graph.



FUNCTION: run_assistant

FUNCTION SIGNATURE

run_assistant(question, thread_id, consumer_category="domestic", billing_period="",
              graph=None)
PARAMETERS

question - Text, or nothing where a run already under way is being carried on.

thread_id - Text. Which run this is.

consumer_category - Text, optional.

billing_period - Text, optional.

graph - Optional. A compiled graph to run on. Where none is given, one is opened.

PURPOSE

Runs one question through the whole flow on its own thread, and reports what happened.

REQUIREMENTS

The run is identified by its thread, so two consumers asking at the same time do not read each other's answers.
A question starts a new run. Nothing given in its place carries on the run already on that thread.
A RUN THAT STOPPED AT THE GATE AND WAS NOT HELD IS CARRIED ON TO THE END WITHOUT ANYBODY BEING ASKED. Stopping before the last node is how a hold is caught; it is not, by itself, a hold. Only a run that the gate actually held waits for a person.
THE OUTCOME CARRIES THE CONSUMER'S ANSWER AND THE INSPECTOR'S REASON SIDE BY SIDE, and carries exactly the published fields - no more and no fewer. What the run was read as, every node it went through in order, and which tools it stands on are all part of the outcome: an answer nobody can trace back is an answer nobody can defend.
The tools called are reported by name, not as the whole record of the calls.
Any channel the run never set comes back empty rather than missing.
RETURNS

A dictionary carrying ASSISTANT_OUTCOME_FIELDS.



FUNCTION: release_held_run

FUNCTION SIGNATURE

release_held_run(thread_id, graph=None)
PARAMETERS

thread_id - Text. The held run to release.

graph - Optional. A compiled graph to run on.

PURPOSE

Lets a person release a run the gate held, so the reply goes out.

REQUIREMENTS

A THREAD NOBODY STARTED RAISES NoSuchThread, and so does a thread whose run already finished and is waiting for nobody. Releasing a run that is not waiting would run the last node a second time.
The hold is cleared and the run is carried on from where it stopped. It is not started again from the question: everything the run established is already on the thread, and asking the model all of it again could produce a different answer from the one the inspector approved.
The released run comes back in the same shape as any other.
RETURNS

A dictionary carrying ASSISTANT_OUTCOME_FIELDS.



MAIN BLOCK

Prints where the threads are kept, the node a run stops before, what a run comes back as, and what an unused thread holds.





MODULE: metermind/api/routers/assistant.py

Two published names, two schemas and two routes. There is no main block: this module is reached through the service.



CONSTANTS FROM config/constants.py

ASSISTANT_THREADS_PATH - Text, held in a module-level name, assistant_threads_path, so a testcase can point the routes at a threads file of its own.



PUBLISHED NAMES

router - The router the two routes are registered on, tagged so they group together in the generated documentation.

opened_graph - Dictionary. Where the compiled graph is kept once it has been opened, so it is opened once for the life of the service and not once per question.



CLASS: AssistantQuestion

FUNCTION SIGNATURE

class AssistantQuestion(BaseModel)
FIELDS



PURPOSE

What a consumer sends.

REQUIREMENTS

AN EMPTY QUESTION IS REFUSED BY THE SCHEMA, before a thread is started and before any model is asked.
A question sent with no thread is a new run. A question sent with one carries on that thread.
RETURNS

Not applicable.



CLASS: AssistantReply

FUNCTION SIGNATURE

class AssistantReply(BaseModel)
FIELDS



PURPOSE

What comes back, for both audiences at once.

REQUIREMENTS

IT CARRIES EXACTLY THE PUBLISHED OUTCOME FIELDS. The endpoint does not choose a subset and does not add to them.
The consumer reads the answer. The inspector reads the rest. Neither is served by a reply that carries only one of the two.
RETURNS

Not applicable.



ROUTE: POST /assistant/questions

FUNCTION SIGNATURE

ask_assistant(asked: AssistantQuestion, carried=Depends(require_signed_in))
PARAMETERS

asked - An AssistantQuestion.

carried - What the signed-in check of Week 3 Day 4 returns.

PURPOSE

Answers one question from a signed-in consumer.

REQUIREMENTS

ANY SIGNED-IN ROLE MAY ASK. It is the consumer's own question.
Where no thread is sent, a new one is made, and it comes back in the reply so the consumer can be told about it later.
The graph is opened once and kept. Opening it per question would reopen the threads file on every call.
THE REPLY IS THE OUTCOME OF THE RUN, UNCHANGED. This route decides nothing about what the consumer is told - that was decided at the gate.
A MODEL THAT CANNOT BE REACHED ANSWERS 503, CARRYING WHY. No key in .env, a service refusing after every retry, an answer that could not be read - all of them are the platform being temporarily unable to answer, not the caller having asked something wrong. Answering 500 would send the caller looking for a fault in their own request.
RETURNS

200 with an AssistantReply. 401 without a token, 422 where the question is empty, 503 where the model cannot be reached.

ROUTE: POST /assistant/threads/{thread_id}/release



FUNCTION SIGNATURE

release_assistant_thread(thread_id: str, carried=Depends(require_inspector))
PARAMETERS

thread_id - Text, from the path. The held run to release.

carried - What the inspector check of Week 3 Day 4 returns.

PURPOSE

Lets an inspector release a run the gate held.

REQUIREMENTS

ONLY AN INSPECTOR MAY RELEASE A HELD RUN. The whole point of the gate is that a person with the standing to decide sees it; a consumer releasing their own hold would make the gate ceremonial.
A THREAD THAT IS NOT WAITING ANSWERS 404, CARRYING WHY. It does not answer 500: the caller asked about something that is not there, which is an answer, not a fault.
Released, the run finishes and the reply goes out in the same shape as any other.
A MODEL THAT CANNOT BE REACHED ANSWERS 503 HERE TOO, and the run stays on its thread to be released again once it can be.
RETURNS

200 with an AssistantReply. 401 without a token, 403 for a role that is not an inspector, 404 for a thread that is not waiting, 503 where the model cannot be reached.





MODULE: metermind/api/application_factory.py

Edited today - no new top-level names. The assistant router is mounted under API_PREFIX, and the service is complete.



INPUT AND OUTPUT

INPUT

Everything the four tools of Week 7 Day 4 reach: database/metermind.sqlite from Week 2 Day 2, artifacts/champion_exception.joblib and output/operating_rule.json from Week 4 Day 4, output/exception_report.csv from Week 5 Day 2, and the vector store under database/tariff_store from Week 7 Day 1. Also artifacts/complaint_category.joblib and artifacts/complaint_urgency.joblib for the triage. Answering a question needs GEMINI_API_KEY set in .env.



RUN COMMAND

python3 -m metermind.assistant.workflow
Then, with the service running and a consumer's token in hand, from a second terminal:

curl -s -X POST http://127.0.0.1:8000/api/v1/assistant/questions \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"question":"Why is reading RDG20000011 billed at that amount?",
       "consumer_category":"domestic","billing_period":"2025-05","thread_id":"thread-one"}'


CONSOLE OUTPUT

threads are kept in : database/assistant_threads.sqlite
a run stops before  : respond, so a held one can be picked up there
a run comes back as : ('thread_id', 'answer', 'held', 'refusal', 'category', 'urgency', 'steps', 'tools_called')
an unused thread has: nothing on it and waits at ()
A question naming a reading the champion reads as one of the held classes comes back with answer set to the published held reply, held naming the class that stopped it, and steps ending at gate with no respond. An inspector releasing that thread gets the same reply shape back with held cleared and the answer written. A question sent with no token answers 401, and releasing a thread nobody started answers 404.

The wording of any answer moves with the model. What must hold is the shape: the published fields all present, the steps in the order the flow runs them, the tools named, and a held run stopped at the gate.



GENERATED FILES

database/assistant_threads.sqlite - Every run, by thread, so a held one can be picked up where it stopped.



CLOSING SECTIONS



OUTPUT

Thirty-seven of the thirty-eight days print something; Week 1 Day 3 is the one that does not, because none of its three modules carries a demonstration. Fifteen of them write no file at all - they deliver library code a later day calls, or a route that answers over the network, and they are validated by their own testcases and by what the main block prints.

Nothing under data or config is ever written to. Every generated file lands in processed_data, database, artifacts or output, all four of which are supplied empty.

Running tests.py also writes into output and database. Testcases that start the real application install the request log of Week 3 Day 2, and the ones that move a case append to the audit trail of Week 3 Day 3. Finding test traffic in output/logs/requests.log and output/audit_trail.csv beside your own runs is expected and harmless.



FLOW DIAGRAM






FILES PRODUCED - WEEK 1 TO WEEK 4









EXPECTED OUTPUT

The thirty-eight days build one service. This is that service running: started, an account created, a token obtained, a reading submitted that cannot have happened, a reading submitted that can, that reading read back and listed, one that is not on file refused, a case moved along the ladder and then refused going backwards, a screening called without a token and then with one, and the assistant asked a question.

Every one of the fourteen calls goes through the middleware of Week 3 Day 2. The four routes written on Week 2 carry no token - they were written twelve days before a token existed - and every route added from Week 3 Day 4 on is declared with the guard it needs.



STARTING THE SERVICE

python3 -m metermind.api.application_factory
INFO:     Started server process [28874]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)


THE SERVICE ANSWERING

GET /api/v1/health - HTTP 200. The one route that needs nothing at all.

{"service":"metermind","status":"up"}


POST /api/v1/accounts - HTTP 201. The password is never echoed back.

{"account_number":"ACC10000123","email_address":"meena@example.in","role":"inspector"}


POST /api/v1/accounts/login - HTTP 200. The token is shown shortened here; it differs on every sign-in.

{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWI...","token_type":"bearer",
 "role":"inspector"}


POST /api/v1/readings with the current reading below the previous - HTTP 201. The reading is accepted, priced and stored; what it is not is billable, and the reason is carried rather than raised.

{"reading_id":"RDG50000001","account_number":"ACC10000123","consumer_category":"domestic",
 "units_consumed":0.0,"energy_charge_inr":0.0,"fixed_charge_inr":150.0,"net_bill_inr":150.0,
 "is_billable":false,"refusal_reasons":["the current reading is below the previous reading and
 the meter cannot have rolled over"]}


POST /api/v1/readings with the same cycle the right way round - HTTP 201.

{"reading_id":"RDG50000002","account_number":"ACC10000123","consumer_category":"domestic",
 "units_consumed":467.0,"energy_charge_inr":2575.7,"fixed_charge_inr":150.0,
 "net_bill_inr":2854.48,"is_billable":true,"refusal_reasons":[]}
Both replies carry the fixed charge of Rs. 150.00 on a 3 kW connection, because that charge is on the sanctioned load and not on what was used. The billable one adds 467 units of energy charge and the electricity duty on it.



GET /api/v1/readings/RDG50000002 - HTTP 200. The same reply the submission returned, read back out of the store.

GET /api/v1/readings?page=1&page_size=2 - HTTP 200.

{"readings":[{"reading_id":"RDG50000001", ...},{"reading_id":"RDG50000002", ...}],
 "page":1,"page_size":2,"total":2}


GET /api/v1/readings/RDG99999999 - HTTP 404.

{"detail":"there is no reading RDG99999999"}


PATCH /api/v1/readings/RDG50000002/status to assigned - HTTP 200, inspector only.

{"reading_id":"RDG50000002","from_status":"raised","to_status":"assigned",
 "recorded_by":"je/1180"}


PATCH /api/v1/readings/RDG50000002/status back to raised - HTTP 409. The ladder only goes one way, and the refusal names what the case may do instead.

{"detail":"a case at assigned may move to inspected, closed_no_fault, not to raised"}


POST /api/v1/screening with no token - HTTP 401.

{"detail":"the token could not be read"}


POST /api/v1/screening with a token - HTTP 200. The first call takes two thirds of a second because the champion is read off disk on that call; every screening after it is answered from the model already in memory.

{"account_number":"ACC10000123","billing_period":"2026-06",
 "exception_class":"genuine_high_usage","confidence":0.6514,"goes_to":"queue_no_action.csv"}


THE ASSISTANT ANSWERING

POST /api/v1/assistant/questions with no key in .env - HTTP 503. Nothing is broken; the service is up and the model is not reachable, so the caller is told to try later rather than sent looking for a fault in their own request.

{"detail":"the assistant could not answer: GEMINI_API_KEY is not set; put it in .env before
 asking the model anything"}


POST /api/v1/assistant/questions with a key in .env - HTTP 200.

Request:

{"question": "Why is my June bill so high?",
 "consumer_category": "domestic", "billing_period": "2026-06"}
The seven nodes ran. The triage read the question as high_bill at routine urgency; the planner chose three tools; two of them refused what they were handed and the third answered; the critic passed the draft and the gate found nothing to hold it on. The run came back as:

"category": "high_bill", "urgency": "routine",
"steps": ["triage","plan","tools","draft","critique","gate","respond"],
"tools_called": ["look_up_reading","calculate_bill","search_tariff_order"],
"held": "", "refusal": ""
What the consumer is sent, in answer:

We cannot explain your high June bill because we do not have access to your specific meter
reading or billing records. Your bill is made up of a fixed charge of Rs. 50.00 per kilowatt of
your approved load, energy charges with a 5% electricity tax, and a discount of Rs. 1.50 per unit
if you use 100 units or less in a billing cycle. If you think there is a mistake, you can contact
our Consumer Grievance Redressal Forum.
That run is worth reading twice, because it is the platform behaving correctly under a question it cannot fully answer. The question named no reading, so the planner had no identifier to hand look_up_reading and invented one, which came back there is no reading RDG202606 on file; calculate_bill was handed a sanctioned load of zero and was refused by its own schema; only search_tariff_order answered, with the order in force for a domestic connection in that period. The resolver was handed all three outcomes, including the two failures, and said plainly that the readings were not available rather than producing a figure - which is what the prompt of Week 8 Day 1 requires and what the critic of Week 8 Day 2 would have objected to. Every rupee figure in the reply comes from the one tool that answered.

A question that names a reading on file behaves differently, and both cases are worth trying. RDG20000011 is a domestic cycle of 560.9 units that the champion reads as genuine_high_usage: the tools answer, the draft carries real figures, and the gate lets it through. RDG20000034 is a domestic cycle of 76.7 units that the champion reads as tamper_suspected: the run comes back with answer set 

to the published held reply, held naming the class that stopped it, and steps ending at gate with no respond.



POST /api/v1/assistant/threads/{thread_id}/release - HTTP 200, inspector only. Where the gate held a run, this is what sends the real answer; the released run carries held cleared and respond on the end of its steps.



POST /api/v1/assistant/threads/nobody-started-this/release - HTTP 404.

{"detail":"there is no run on thread nobody-started-this to release"}
The wording of every model-written line differs between runs. The figures the reply quotes, the tools the plan chose, the class the champion read and the steps the run recorded do not.



THE SERVICE'S OWN RECORD

Uvicorn reports each call as it is served. The request log of Week 3 Day 2 writes a line of its own into output/logs/requests.log - the clock reading, the method, the path, the status and the milliseconds, separated by pipes - and the audit trail of Week 3 Day 3 writes one row per case move into output/audit_trail.csv.

1786648785.787|GET|/api/v1/health|200|2.1
1786648786.119|POST|/api/v1/accounts|201|321.3
1786648786.357|POST|/api/v1/accounts/login|200|226.7
1786648786.457|POST|/api/v1/readings|201|32.4
1786648786.475|POST|/api/v1/readings|201|6.2
1786648786.494|GET|/api/v1/readings/RDG50000002|200|7.4
1786648786.512|GET|/api/v1/readings|200|6.2
1786648786.525|GET|/api/v1/readings/RDG99999999|404|2.7
1786648786.542|PATCH|/api/v1/readings/RDG50000002/status|200|8.4
1786648786.555|PATCH|/api/v1/readings/RDG50000002/status|409|3.5
1786648786.568|POST|/api/v1/screening|401|4.0
1786648797.834|POST|/api/v1/screening|200|784.7
1786648797.935|POST|/api/v1/assistant/questions|503|90.8
1786648797.948|POST|/api/v1/assistant/threads/nobody-started-this/release|404|2.3
recorded_at,actor,role,reading_id,from_status,to_status
2026-08-13T19:19:46.541715+00:00,je/1180,inspector,RDG50000002,raised,assigned
Every call is logged, whether it was answered or refused - the 401, the 404, the 409 and the 503 are all there beside the successes, because a log that recorded only what worked would be no use the day something does not. The clock readings, the durations and the process number differ on every run, and so does the token.



IMPLEMENTATION STEPS

Step 1 - Move into the project directory. Every command in this document is run from here, and every path in it is relative to it.

cd Project


Step 2 - Install the dependencies. The libraries that do the arithmetic are pinned to exact versions, so the figures printed in this document reproduce on your machine.

pip install -r requirements.txt


Step 3 - Put the language model settings into .env at the project root. The file is supplied with both values empty, and both have to be filled in before any module that reaches the model will run. A free-tier key is obtained from the Google AI Studio console.

GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.1-flash-flash


Step 4 - Run each day's module as it is written. A script is run by its path and a package module with the -m switch, always from the project root.

python3 scripts/day01_bill_from_reading.py
python3 -m metermind.core.entities


Step 5 - Run the days in order the first time through. A day reads what earlier days wrote, so Week 4 Day 5 cannot sort readings into queues before Week 4 Day 4 has saved a champion, and Week 7 Day 2 cannot answer before Week 7 Day 1 has built the store. The OUTPUT section above states which day produces which file. Week 7 Day 1 downloads the embedding model on its first run, which is roughly ninety megabytes.



Step 6 - Serve the platform.

python3 -m metermind.api.application_factory


Step 7 - Try the service. The interactive documentation is at http://127.0.0.1:8000/docs, where the Authorize button accepts the token the login returns. Everything added from Week 3 Day 4 on requires it - the listing, the case move, the screening and the assistant.

curl -s -X POST http://127.0.0.1:8000/api/v1/accounts \
  -H "Content-Type: application/json" \
  -d '{"account_number":"ACC10000123","email_address":"meena@example.in",
       "password":"Chennai#2026","role":"inspector"}'

TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v1/accounts/login \
  -H "Content-Type: application/json" \
  -d '{"account_number":"ACC10000123","password":"Chennai#2026"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -s -X POST http://127.0.0.1:8000/api/v1/assistant/questions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"Why is reading RDG20000011 billed at that amount?",
       "consumer_category":"domestic","billing_period":"2025-05"}'


Step 8 - Run the testcases. Every day adds between three and five of them, and the whole file is present from the first day. Finish a day and that day's testcases and every earlier day's pass together, while the rest fail because those days have not been written yet. The whole file runs in under a minute, and reaches one hundred and seventy-eight passing on Week 8 Day 3.

python3 -m pytest tests.py -v


FINAL OUTPUT




Zip - IP3.zip ( 3.1 MB )
"""Run from ~/project/workspace/Project (same folder as tests.py).
 
    python3 submit_week.py 3        # wipes and pulls the Week 3 standalone snapshot
    python3 submit_week.py 5        # wipes and pulls the Week 5 standalone snapshot
    python3 submit_week.py 8        # wipes and pulls the full, current codebase (latest.zip)
 
After this runs and you've clicked Submit, restore the full codebase with:
    python3 sync.py
"""
 
import os
import shutil
import subprocess
import sys
import urllib.request
 
BASE_URL = "https://metermind-delivery.onrender.com"
 
if len(sys.argv) != 2 or not sys.argv[1].isdigit():
    print("usage: python3 submit_week.py ")
    raise SystemExit(1)
 
week = int(sys.argv[1])
if not 3 <= week <= 8:
    print("only weeks 3 through 8 have a standalone snapshot")
    raise SystemExit(1)
 
zip_name = "latest.zip" if week == 8 else f"week{week}-submission.zip"
zip_url = f"{BASE_URL}/{zip_name}"
 
print("wiping metermind/ and scripts/ ...")
shutil.rmtree("metermind", ignore_errors=True)
shutil.rmtree("scripts", ignore_errors=True)
 
print(f"downloading {zip_url} ...")
try:
    urllib.request.urlretrieve(zip_url, zip_name)
except Exception as failed:
    print(f"download failed: {failed}")
    raise SystemExit(1)
 
print("extracting ...")
import zipfile
with zipfile.ZipFile(zip_name, "r") as zip_file:
    zip_file.extractall(".")
 
print(f"running pytest for weeks 1 through {week} ...\n")
filter_expr = " or ".join(f"week{n}_" for n in range(1, week + 1))
os.system(f'python3 -m pytest tests.py -v -k "{filter_expr}"')
 
print(
    f"\n\nThis is the Week {week} snapshot only - Week {week + 1} onward is not present.\n"
    "After submitting, restore the full codebase with: python3 sync.py"
)
 
 