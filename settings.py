"""What this app shows. Change this file and queries/rows.sql first; most apps need nothing else."""

APP = "Campaign Finder"
EYEBROW = "Travel marketing"
QUESTION = "Find what gets people booking"      # the banner headline, shown in capitals: six words at most
SCOPE = "Search every campaign, see how it did and open one for the detail."

DATE = "month"           # the date column, or None if the query has no date
ITEM = "campaign"        # the column with one result card per value: a campaign, tour, sailing or hotel
ITEMS = "campaigns"      # the plural, for "48 campaigns found"
KIND = "product"         # the column for the tabs along the top, or None. Best with 2 to 5 values
FILTERS = {              # every text column the page uses, including ITEM and KIND. The rest become search boxes, up to three
    "campaign": "Campaign",
    "product": "Product",
    "channel": "Channel",
    "customer_type": "Customer type",
}

# What to measure: 1 to 5, most important first. Each is a column to add up, or one column divided by another.
# Give a rate as its two parts. A finished rate can't be added up or averaged when someone filters.
#   show: "count", "money" or "percent"    good: "up", "down", or None where neither way is better
MEASURES = [
    dict(name="Bookings", add="bookings", show="count", good="up"),
    dict(name="Cost per booking", add="spend", over="bookings", show="money", good="down"),
    dict(name="Spend", add="spend", show="money", good=None),
    dict(name="Click rate", add="clicks", over="sends", show="percent", good="up"),
]
FEW = 30                 # below this many of the first measure, the card says there is too little to judge. 0 turns it off

SOURCE = "Invented sample data."
DEFINITIONS = ["Bookings here are made up. In a real app, this says what counts as a booking and how it is credited."]

NAMES = {"FTB": "First-time", "STB": "Second-time", "RPT": "Repeat"}   # values to spell out
PARAMS = {"start_date": "2023-02-01"}   # values for the :name binds in queries/rows.sql
