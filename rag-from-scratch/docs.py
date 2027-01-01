"""The provided world: documents, two tenants, and a labelled set of questions. Not an exercise.

DOCS[doc_id] = {"tenant": ..., "title": ..., "text": ...}. Two tenants share the service:
"alder" (a bicycle shop) and "birch" (a bakery). Their documents must never mix.

QUESTIONS is the evaluation set: each question names the document that answers it and the
exact words of the answer, which appear once in that document. gold(q) turns them into a
span {"doc", "start", "end"}: a chunk is relevant when it holds the whole span.

ARCHIVED documents exist but were never indexed. A question about one cannot be answered
from the collection, whatever the retriever does.
"""

DOCS = {
    "alder-returns": {
        "tenant": "alder", "title": "Returns policy",
        "text": (
            "You can return any unused item within 30 days of delivery for a full refund. "
            "Bicycles must be returned with all original parts and no more than 50 kilometres on the "
            "odometer. Custom wheel builds cannot be returned. Refunds go back to the original payment "
            "method within 5 business days after we receive the item. To start a return, email "
            "returns@alder.example with your order number. We send a prepaid label for orders over 100 euros; "
            "for smaller orders the customer pays the return shipping."),
    },
    "alder-warranty": {
        "tenant": "alder", "title": "Warranty",
        "text": (
            "Every frame we sell carries a lifetime warranty against manufacturing defects for the first owner. "
            "Components such as brakes, chains and gears are covered for two years. The warranty does not cover "
            "crash damage, normal wear or racing use. To make a claim, bring the bicycle and the receipt to any "
            "Alder store; a mechanic inspects it within one week. If the defect is confirmed we repair or "
            "replace the part at no cost. Shipping a bicycle to us for a claim is at the owner's expense."),
    },
    "alder-shipping": {
        "tenant": "alder", "title": "Shipping",
        "text": (
            "Orders placed before 2 pm ship the same working day. Standard delivery in the country takes two "
            "to four days and costs 6 euros; it is free for orders over 80 euros. Express delivery arrives the "
            "next day and costs 15 euros. Bicycles ship 90 percent assembled in a reinforced box; you only "
            "need to fit the pedals and turn the handlebar. We do not ship bicycles outside the European Union. "
            "Every parcel has a tracking number, sent by email when it leaves the warehouse."),
    },
    "alder-stores": {
        "tenant": "alder", "title": "Stores and opening hours",
        "text": (
            "Alder has two stores. The harbour store at 12 Quay Street opens Monday to Saturday from 9 am to "
            "7 pm. The hill store at 4 Orchard Lane opens Tuesday to Sunday from 10 am to 6 pm and is closed on "
            "Mondays. Both stores are closed on public holidays. The workshop at the harbour store takes "
            "repairs without an appointment; the hill store workshop works by appointment only. Parking is "
            "free for customers behind the harbour store."),
    },
    "alder-maintenance": {
        "tenant": "alder", "title": "Looking after your bicycle",
        "text": (
            "Check the tyre pressure every week; road tyres need 6 to 8 bar and mountain bike tyres 1.5 to 2.5 "
            "bar. Clean and lubricate the chain every 300 kilometres, or after every ride in the rain. A chain "
            "stretches as it wears and should be replaced when it has stretched by 0.5 percent, usually after "
            "3000 to 5000 kilometres. Brake pads should be replaced when the groove in the pad is gone. We "
            "recommend a full service once a year; the basic service costs 60 euros and takes one day."),
    },
    "alder-faq": {
        "tenant": "alder", "title": "Frequently asked questions",
        "text": (
            "Can I return a bicycle bought in a store? Yes, store purchases follow the same returns policy as "
            "online orders. Do you sell gift cards? Gift cards from 20 to 500 euros are sold in both stores and "
            "never expire. How do I track my order? Use the tracking number in your shipping email. Can I pay "
            "in instalments? Orders over 400 euros can be paid in three monthly instalments without interest. "
            "Do you buy used bicycles? We take used bicycles in part exchange when you buy a new one."),
    },
    "alder-rental": {
        "tenant": "alder", "title": "Bicycle rental",
        "text": (
            "City bicycles can be rented at the harbour store for 18 euros a day or 70 euros a week. Electric "
            "bicycles cost 35 euros a day. A deposit of 200 euros is taken on a card and released when the "
            "bicycle comes back. Rental bicycles must be returned by 6 pm on the last day; a late return costs "
            "a full extra day. Helmets and locks are included in the price. Damage beyond normal use is "
            "charged at the cost of repair."),
    },
    "alder-rides": {
        "tenant": "alder", "title": "Group rides",
        "text": (
            "Every Sunday a free group ride leaves the harbour store at 9 am. The route is 40 to 60 "
            "kilometres at an easy pace, and nobody is left behind. A shorter family ride of 15 kilometres "
            "starts at 10 am on the first Saturday of the month. Riders must wear a helmet and bring lights "
            "between October and March. You do not need to book; just come ten minutes early."),
    },
    "birch-allergens": {
        "tenant": "birch", "title": "Allergens",
        "text": (
            "All our bread is baked in one kitchen that also handles nuts, sesame and milk, so we cannot "
            "guarantee that any product is free of them. The rye loaf contains no wheat but does contain "
            "gluten. Our vegan range is made without eggs, milk or butter and is marked with a green label. "
            "The full list of allergens for each product is printed on the shelf card and on the bag. Ask the "
            "staff for the allergen folder if a shelf card is missing."),
    },
    "birch-catering": {
        "tenant": "birch", "title": "Catering orders",
        "text": (
            "We cater for events of 10 to 200 people. Catering orders must be placed at least 72 hours in "
            "advance, and a deposit of 30 percent confirms the booking. Delivery is free within 10 kilometres "
            "of the bakery; further away it costs 1 euro per kilometre. You can cancel for free up to 48 hours "
            "before the event; after that the deposit is kept. Platters come on reusable trays that we collect "
            "the next day."),
    },
    "birch-loyalty": {
        "tenant": "birch", "title": "Loyalty card",
        "text": (
            "The Birch loyalty card is free. Every purchase earns one stamp per 5 euros spent, and ten stamps "
            "give you a free loaf of your choice. Stamps expire twelve months after they are earned. The card "
            "also gives 10 percent off birthday cakes ordered through the shop. A lost card can be replaced at "
            "the counter; the stamps are kept if the card was registered online."),
    },
    "birch-hours": {
        "tenant": "birch", "title": "Opening hours",
        "text": (
            "The bakery opens Tuesday to Saturday from 7 am to 6 pm and on Sunday from 8 am to 1 pm. It is "
            "closed on Mondays. Bread from the day before is sold at half price from 4 pm. On public holidays "
            "the bakery opens from 8 am to noon. Parking is on the street; the nearest car park is behind the "
            "town hall."),
    },
    "birch-delivery": {
        "tenant": "birch", "title": "Bread delivery",
        "text": (
            "Our bread subscription brings fresh bread to your door before 7 am. One delivery costs 3 euros on "
            "top of the bread; a weekly subscription of five deliveries costs 12 euros. You choose the loaves "
            "in the app and can change them until 8 pm the evening before. The subscription can be paused or "
            "cancelled at any time without a fee."),
    },
    "birch-cakes": {
        "tenant": "birch", "title": "Celebration cakes",
        "text": (
            "Celebration cakes are made to order and must be ordered at least five days in advance. A deposit "
            "of 50 percent is paid when you order. Cakes for up to 12 people cost 35 euros; every extra 6 "
            "people add 15 euros. We can write a message of up to 30 characters on the cake. Cakes are "
            "collected from the bakery; we do not deliver cakes."),
    },
}

ARCHIVED = {
    "alder-returns-2019": {
        "tenant": "alder", "title": "Returns policy (2019)",
        "text": ("Until 2019, returns were accepted within 14 days, and a restocking fee of 10 percent was "
                 "charged on bicycles."),
    },
}

# (question, tenant, document that answers it, the exact answer words in that document)
QUESTIONS = [
    ("How many days do I have to return an item?", "alder", "alder-returns", "within 30 days of delivery"),
    ("Can I return a custom wheel build?", "alder", "alder-returns", "Custom wheel builds cannot be returned"),
    ("How long until my refund arrives?", "alder", "alder-returns", "within 5 business days"),
    ("Who pays for return shipping on a small order?", "alder", "alder-returns", "the customer pays the return shipping"),
    ("How long is the frame warranty?", "alder", "alder-warranty", "lifetime warranty"),
    ("Are brakes and chains covered by the warranty, and for how long?", "alder", "alder-warranty", "covered for two years"),
    ("Does the warranty cover crash damage?", "alder", "alder-warranty", "does not cover crash damage"),
    ("How fast is a warranty claim inspected?", "alder", "alder-warranty", "within one week"),
    ("When must I order for same day shipping?", "alder", "alder-shipping", "before 2 pm"),
    ("How much does express delivery cost?", "alder", "alder-shipping", "costs 15 euros"),
    ("Is delivery free for large orders?", "alder", "alder-shipping", "free for orders over 80 euros"),
    ("Do you ship bikes to Switzerland or other countries outside the EU?", "alder", "alder-shipping",
     "We do not ship bicycles outside the European Union"),
    ("When is the hill store open?", "alder", "alder-stores", "Tuesday to Sunday from 10 am to 6 pm"),
    ("Do I need an appointment for a repair at the harbour?", "alder", "alder-stores", "without an appointment"),
    ("Where can customers park?", "alder", "alder-stores", "behind the harbour store"),
    ("What pressure should road tyres have?", "alder", "alder-maintenance", "6 to 8 bar"),
    ("How often should I oil the chain?", "alder", "alder-maintenance", "every 300 kilometres"),
    ("When is a worn chain replaced?", "alder", "alder-maintenance", "stretched by 0.5 percent"),
    ("What does a yearly service cost?", "alder", "alder-maintenance", "costs 60 euros"),
    ("Was there a restocking fee on returned bicycles?", "alder", "alder-returns-2019", "restocking fee of 10 percent"),
    ("Is the rye loaf wheat free?", "birch", "birch-allergens", "contains no wheat but does contain gluten"),
    ("How do I recognise vegan products?", "birch", "birch-allergens", "marked with a green label"),
    ("How early must a catering order be placed?", "birch", "birch-catering", "at least 72 hours in advance"),
    ("What deposit confirms a catering booking?", "birch", "birch-catering", "a deposit of 30 percent"),
    ("Until when can I cancel catering for free?", "birch", "birch-catering", "up to 48 hours before the event"),
    ("How many stamps for a free loaf?", "birch", "birch-loyalty", "ten stamps"),
    ("Do loyalty stamps expire?", "birch", "birch-loyalty", "twelve months after they are earned"),
    ("What discount do cardholders get on birthday cakes?", "birch", "birch-loyalty", "10 percent off birthday cakes"),
    ("Do gift cards expire?", "alder", "alder-faq", "never expire"),
    ("Can I spread the payment over several months?", "alder", "alder-faq", "three monthly instalments without interest"),
    ("How much is it to rent an e-bike for a day?", "alder", "alder-rental", "Electric bicycles cost 35 euros a day"),
    ("By what time must a rental bike come back?", "alder", "alder-rental", "returned by 6 pm on the last day"),
    ("When does the Sunday group ride start?", "alder", "alder-rides", "leaves the harbour store at 9 am"),
    ("Do I have to book a group ride?", "alder", "alder-rides", "You do not need to book"),
    ("When is the bakery open on Sunday?", "birch", "birch-hours", "on Sunday from 8 am to 1 pm"),
    ("Is yesterday's bread cheaper?", "birch", "birch-hours", "sold at half price from 4 pm"),
    ("What does a weekly bread subscription cost?", "birch", "birch-delivery", "five deliveries costs 12 euros"),
    ("How far ahead must I order a celebration cake?", "birch", "birch-cakes", "at least five days in advance"),
    ("Do you deliver cakes?", "birch", "birch-cakes", "we do not deliver cakes"),
]



def text_of(doc_id):
    """The text of a document, indexed or archived."""
    return (DOCS.get(doc_id) or ARCHIVED[doc_id])["text"]


def gold(question):
    """{"doc", "start", "end"}: where the answer of a QUESTIONS row sits in its document."""
    _, _, doc_id, answer = question
    text = text_of(doc_id)
    start = text.index(answer)
    assert text.count(answer) == 1, f"{answer!r} appears more than once in {doc_id}"
    return {"doc": doc_id, "start": start, "end": start + len(answer)}


def eval_set():
    """[{"q", "tenant", "answer", "gold"}] for every row of QUESTIONS."""
    return [{"q": row[0], "tenant": row[1], "answer": row[3], "gold": gold(row)} for row in QUESTIONS]


def collection():
    """{doc_id: text} of the indexed documents (not the archived ones)."""
    return {doc_id: doc["text"] for doc_id, doc in DOCS.items()}
