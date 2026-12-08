# Intent map data: Larkhob, a fictional premium kitchen brand.
# Journey steps (stage, title, description) and customer needs with their lens codes.
# Edit this file to change the example; then run build_map.py again.

STEPS = [
 # pre-purchase
 ("pre","Work out what I actually need","Work out what kind of product does the job I have in mind before I start looking."),
 ("pre","Search for it","Search the shop for something that does what I need, in my own words."),
 ("pre","Browse a category","Browse a category to see what exists and what the range looks like."),
 ("pre","See what is new and popular","See new arrivals, best sellers and what other people are buying."),
 ("pre","Compare options","Compare two or three options side by side on features and price."),
 ("pre","Check size and weight","Check the size, weight and dimensions."),
 ("pre","Check materials and safety","Check what it is made of and whether it is safe: coatings, plastics, oven and heat limits."),
 ("pre","Check what it can do","Check what it can handle and what it is for: capacity, settings, the foods and jobs it copes with, and what it is not designed to do."),
 ("pre","Read reviews","Read reviews and ratings from other customers who bought it."),
 ("pre","Check price and offers","Check the price, any sale, discount or bundle offer."),
 ("pre","Check it fits what I own","Check it is compatible with the devices, accessories or kit I already own."),
 ("pre","Find a gift","Find a gift for someone else within a budget."),
 ("pre","Ask before buying","Ask the shop a question before buying and get an answer."),
 ("pre","Check delivery before committing","Check delivery cost and how quickly it will arrive before deciding."),
 # during
 ("during","Choose a variant","Choose the colour, size or model variant I want."),
 ("during","Get told when it's back","Find out whether an out-of-stock colour or size is coming back, sign up to be told, or learn that it has been discontinued."),
 ("during","Add engraving","Add personalisation or engraving with a name or message."),
 ("during","Review the basket","Review the basket, quantities and total before checkout."),
 ("during","Enter the address","Enter the delivery address and contact details."),
 ("during","Choose delivery speed","Choose standard or express delivery and a delivery date."),
 ("during","Use a discount code","Apply a discount or voucher code to the order."),
 ("during","Check out as a guest","Check out without creating an account."),
 ("during","Pay","Pay securely by card or wallet."),
 ("during","Get confirmation","Get an order confirmation email with what I bought."),
 ("during","Change or cancel an order","Change or cancel an order after placing it, and know my right to cancel within 14 days."),
 # post
 ("post","Track the delivery","Track the parcel and know when it will arrive."),
 ("post","Unbox and set up","Unbox the product and set it up for the first time."),
 ("post","Learn to use it","Learn how to use it properly from instructions or a video."),
 ("post","Learn from guides and articles","Learn skills and techniques from the brand's guides, articles and recipes, from first steps to more advanced use."),
 ("post","Clean and care","Clean it and look after it so it lasts."),
 ("post","Service and maintain","Descale, re-proof, condition or service it so it keeps working well."),
 ("post","Get help","Contact customer service when something is wrong with the order or product."),
 ("post","Return for a refund","Return it within the return window and get my money back."),
 ("post","Exchange it","Exchange it for a different size or colour."),
 ("post","Repair under warranty","Get it repaired or replaced under the warranty."),
 ("post","Find out what went wrong","Find out why it is wearing out, marked or not working, and whether that is normal, from the brand's help pages, other owners' reviews or outside experts."),
 ("post","Get safety advice","Find out whether it is still safe to use after damage, a fault or a strange smell, and what to do now."),
 ("post","Fix damage myself","Find out how to fix the damage myself, compare the products that do it, and buy what I need."),
 ("post","Send it to the brand for repair","Send it to the brand's repair service, get a quote and a timescale, and get it back fixed."),
 ("post","Restore or value something old","Get something old or handed down restored, valued or checked, and find out what that would cost."),
 ("post","Buy spares","Buy spare parts, replacement cushions, filters or accessories for it."),
 ("post","Reorder","Buy the same thing again quickly."),
 ("post","Recycle it","Dispose of or recycle it at the end of its life."),
]

# Larkhob: a fictional premium kitchen brand. Categories: C cookware, T coffee and tea, A small appliances, K care and accessories, G across the range.
# Codes: shopper type, AI conversation type, price tier, agent delegation, where the answer lives (B brand, M both, X outside).
LARKHOB = [
 ("pre","C","I'm moving into my first flat with an induction hob. Which pans do I actually need to start with, and which can wait?","R F P S M"),
 ("pre","C","Is this frying pan's coating PTFE-free? I've read worrying things about non-stick and I don't know what to believe.","R C P S X"),
 ("pre","C","Will the casserole fit in a standard oven with the lid on? I need the height including the knob.","P S P A B"),
 ("pre","C","Does the copper set work on induction, or do I need a separate disc?","P S L S B"),
 ("pre","C","Is a tri-ply stainless pan really better than aluminium for someone who cooks every night?","R C P S X"),
 ("pre","C","I want one good pan that does eggs in the morning and a stir-fry at night.","R F P S M"),
 ("pre","C","How heavy is the cast-iron casserole when it's full? I have weak wrists.","R N P S M"),
 ("pre","C","Do the handles get hot after twenty minutes on the hob?","R S P S M"),
 ("pre","C","Which pans can go from the hob straight into a 250 degree oven?","R S P S B"),
 ("pre","C","Is the hand-hammered copper range worth three times the price of the stainless one, or is it just for show?","R C L K X"),
 ("pre","T","I want my first espresso machine. I drink two flat whites a day and I've never steamed milk.","R F P S M"),
 ("pre","T","Which grinder works with this machine for both espresso and filter?","P S P S B"),
 ("pre","T","We live in a hard water area. Will the machine scale up quickly, and does it have a filter?","R S P S M"),
 ("pre","T","How loud is the grinder at six in the morning in a small flat?","R S P S X"),
 ("pre","T","How much electricity does the machine use if I leave it on standby?","R S P S X"),
 ("pre","T","I'm blind. Can I use this coffee machine without reading the display?","R N P S X"),
 ("pre","T","Is there a kettle that heats water to the right temperature for green tea?","P S M A B"),
 ("pre","T","I have arthritis. I need a kettle I can fill, lift and pour without much grip.","R N P S X"),
 ("pre","T","What's the real difference between the two espresso machines apart from the steam wand?","R C P S B"),
 ("pre","T","Do I need a water filter jug as well, or does the machine's own filter do the job?","R S P S M"),
 ("pre","A","Will the blender crush ice for smoothies, or only soft fruit?","P S P S B"),
 ("pre","A","Can the food processor make bread dough, or will it struggle?","R S P S M"),
 ("pre","A","Is the toaster wide enough for sourdough slices?","P S M A B"),
 ("pre","A","Which food processor is easy to clean for someone who hates washing up?","R F P S X"),
 ("pre","A","Will the stand mixer fit under my wall cupboards? I have 45 centimetres of clearance.","P S P A B"),
 ("pre","A","Is the blender jug BPA-free?","P S M A B"),
 ("pre","A","My mum has early dementia. Is there a kettle or toaster that switches itself off?","O F M S X"),
 ("pre","A","I need a toaster that is easy to see and use with low vision: big buttons, high contrast.","R N M S X"),
 ("pre","K","Which descaler is safe for this espresso machine? I don't want to void the warranty.","P S M A B"),
 ("pre","K","Do I need a special cleaner for copper, or will lemon and salt do?","R S L S X"),
 ("pre","K","Are the replacement filters still sold for last year's kettle?","P S M A B"),
 ("pre","K","Is there a subscription for descaler and filters so I never run out?","P S M A B"),
 ("pre","G","I need a wedding present from their list, under a hundred pounds, that will still be in their kitchen in ten years.","O F P S M"),
 ("pre","G","My dad has just retired and wants to learn to cook. Where do I even start?","O E P S X"),
 ("pre","G","What's new this season? Nothing in mind, just looking.","B E P K B"),
 ("pre","G","What are people buying as kitchen presents this Christmas?","B E M S X"),
 ("pre","G","I love the green enamel colour. What else comes in it?","B C L K B"),
 ("pre","G","Something nice for a friend's new kitchen. No idea what yet.","B E P S M"),
 ("pre","G","Is the sale price on the casserole actually lower than usual?","H S P A X"),
 ("pre","G","Is there a bundle that works out cheaper than the machine and grinder separately?","H S P A B"),
 ("pre","G","Anything in the sale under thirty pounds that makes a decent present?","H F M A B"),
 ("pre","G","Is there a cheaper pan that does the same job? I don't need the copper finish.","H X M A M"),
 ("pre","G","Will it arrive before Saturday if I order today?","O S M A B"),
 ("pre","G","Can I return a gift if they already have one, without them seeing the price?","O S P A B"),
 ("pre","G","Can I talk to someone who knows the products? I don't know what I need.","O E P K B"),
 ("pre","G","How long will it last? I want to buy one good set rather than replace cheap pans every two years.","R C P K X"),
 ("pre","G","Where is the cookware made and under what conditions?","R C L K M"),
 ("pre","G","Can these be repaired if they break, or do they go in the bin?","R S P S B"),
 ("pre","G","Are the reviews from people who used it for months, or just from unboxing it?","R S P S X"),
 ("pre","G","Can I see the pan in a shop before I buy? The weight matters to me.","R S P K B"),
 ("during","K","Can I see what the engraving on the chopping board will look like before I pay?","O S P K B"),
 ("during","G","The green colour is out of stock in this size. Will it come back?","P S P A B"),
 ("during","G","I want to send it straight to the couple with a gift note and no price inside.","O N P A B"),
 ("during","G","The checkout timed out while I was looking for my card. Do I have to start again?","P S M A B"),
 ("during","G","Why is the delivery charge only shown at the last step?","H S M A B"),
 ("during","G","My discount code says it's invalid but the email says it runs until Sunday.","H S M A B"),
 ("during","T","Can I pay for the espresso machine in instalments without a credit check?","H S P S B"),
 ("during","G","I'm ordering for our café. Can I get a VAT invoice with the business name?","P N P A B"),
 ("during","G","The address form won't accept my flat number.","P S M A B"),
 ("during","G","Which delivery option is cheapest and still arrives before the weekend?","H C M A B"),
 ("during","C","Can I change the pan size after I've placed the order?","P S M A B"),
 ("during","G","The error message says something is wrong but not which field.","P S M A B"),
 ("during","G","I use voice control and the pay button doesn't respond to its name.","P S M A B"),
 ("during","G","Can I collect from a shop instead of having a heavy box left on the doorstep?","P S M A B"),
 ("during","C","I want the casserole sent to my sister and the rest to me.","O N P A B"),
 ("during","G","Is my card saved securely or do I enter it every time?","P S M A B"),
 ("post","G","The parcel says delivered but nothing arrived.","P S M A B"),
 ("post","T","How do I set up the grinder? The instructions are only pictures.","O S P S B"),
 ("post","C","The non-stick coating is wearing off after three months. Am I using the wrong utensils?","W F M S X"),
 ("post","C","My cast-iron pan has gone rusty after the dishwasher. Can I save it?","W F P S X"),
 ("post","T","How do I descale the machine without damaging it?","W S P S B"),
 ("post","T","My espresso tastes sour. Is it the beans, the grind or the machine?","W F P S X"),
 ("post","C","The enamel on the casserole has chipped. Is it still safe to cook in?","W S P S X"),
 ("post","C","My grandmother left me her copper pans. Can they be re-tinned, and what would it cost?","W E L K X"),
 ("post","A","The blender jug has cracked. Can I buy just the jug?","P S P A B"),
 ("post","K","Time to reorder the water filters. Same ones as last time.","P S M A B"),
 ("post","T","The machine shows an error light I can't find in the manual.","W F P S M"),
 ("post","A","It's not what I expected from the photos. How do I send it back and how long does the refund take?","O S P A B"),
 ("post","G","I lost the receipt. Is the guarantee still valid?","P S P A B"),
 ("post","A","The kettle lid hinge has snapped. Is that covered?","P S M S B"),
 ("post","T","I want the same machine for my brother. I can't remember which model it was.","P F P A B"),
 ("post","A","How do I dispose of an old toaster safely? Can it go in the bin?","O S M A X"),
 ("post","C","I'm selling my copper set second-hand. How do I prove it's genuine?","O S L S B"),
 ("post","A","The manual PDF doesn't work with my screen reader.","P S P S B"),
 ("post","G","The return label needs a printer and I don't have one.","O S M A B"),
 ("post","G","Is the 14-day return period from when I ordered or when it arrived?","P S M A M"),
 ("post","A","I want to register the mixer so I hear about recalls, without signing up to marketing.","P N P A B"),
 ("post","T","My son wants to learn proper latte art. Is there a beginner's guide?","W E P S X"),
 ("post","C","How often should I season the cast-iron pan, and with what oil?","W S P S M"),
 ("post","C","Can I use metal utensils on the stainless pans, or will they scratch?","W S P S B"),
 ("post","T","The milk frother is leaving a film. How do I clean it properly?","W S P S B"),
 ("post","K","Which cleaner gets burnt-on grease off the bottom of a stainless pan?","W F M A M"),
 ("post","A","The food processor has started smelling of burning. Is it safe to use?","W S P S M"),
 ("post","T","Can I use oat milk in the frother, or will it damage it?","W S P S M"),
 ("post","C","Is it normal for the stainless pan to have rainbow marks?","W S P S X"),
 ("post","K","Do you sell a replacement gasket for the pressure cooker?","P S M A B"),
 ("pre","G","The product photos have no descriptions, so my screen reader just says 'image'. What does the kettle look like?","R S P S B"),
 ("pre","G","Is the Larkhob shop step-free, and is there somewhere to sit while I wait?","R S P K B"),
 ("pre","G","The delivery driver only rings once and I can't get to the door quickly. Can they wait or leave it with a neighbour?","P S M A B"),
 ("post","G","I'm deaf. Can I contact customer service by chat or text instead of phone?","P S M S B"),
 ("post","G","Can I get the care instructions in large print or as audio?","W S P S B"),
 # Larkhob Atelier: numbered limited editions and made-to-order pieces
 ("pre","C","The copper set is a numbered limited edition, but it ships in batches. Is a second batch more than the number you announced?","R C L K B"),
 ("pre","C","Can I order a pan made to a size that fits my old range cooker?","P N L K B"),
 ("pre","T","How long is the wait for a made-to-order espresso machine, and can I see and touch the finish in a shop first?","R F L K B"),
 ("pre","G","Can I book a private appointment to see the Atelier pieces before ordering?","B E L K B"),
 ("pre","T","The brass espresso machine is hand-finished. Will every one look slightly different?","R C L K B"),
 ("pre","G","I want to commission a set as a wedding gift. Can it arrive gift-wrapped with a handwritten card?","O F L K B"),
 ("during","G","I'm paying a deposit for a commission. What happens if I change my mind?","P S L K B"),
 ("during","C","Can I approve the engraving and the finish before the piece is made?","P S L K B"),
 ("post","G","Does a limited-edition piece come with a certificate, and how do I register it in my name?","W S L K B"),
 ("post","C","My numbered pan arrived with a scratch. Will you make me another from the same edition?","W S L K B"),
 ("post","C","Is it worth insuring the Atelier set, and do you give a valuation?","W E L S M"),
 ("post","T","Who services a hand-built espresso machine, and will parts still exist in twenty years?","W C L K B"),
]
# New needs raised on the Signal desk (exported from the map as data/new_needs.json). Each needs a category and
# lens codes before it joins the map, like every need above: add "cat" and "lens" to its entry in that file.
import json as _json, os as _os
_NEW = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data", "new_needs.json")
FROM_SIGNAL = {}
if _os.path.exists(_NEW):
    with open(_NEW, encoding="utf-8") as _f:
        _new = _json.load(_f)
    _uncoded = [n["t"] for n in _new if not (n.get("cat") and n.get("lens"))]
    if _uncoded:
        raise SystemExit("data/new_needs.json: code these needs first (add \"cat\" and \"lens\", as in LARKHOB):\n  " + "\n  ".join(_uncoded))
    _have = {t for _, _, t, _ in LARKHOB}
    for _n in _new:
        if _n["t"] not in _have:
            LARKHOB.append((_n["stage"], _n["cat"], _n["t"], _n["lens"]))
            FROM_SIGNAL[_n["t"]] = _n.get("from", "")

NEEDS = [(st, t) for st, _, t, _ in LARKHOB]
NEED_LENS = [c for _, _, _, c in LARKHOB]
CATS = [c for _, c, _, _ in LARKHOB]
STEP_TYPE = {
 "Work out what I actually need":"R","Search for it":"P","Browse a category":"B","See what is new and popular":"B",
 "Compare options":"R","Check size and weight":"R","Check materials and safety":"R","Check what it can do":"R","Get told when it's back":"P","Change or cancel an order":"O","Learn from guides and articles":"W","Get safety advice":"W","Read reviews":"R","Check price and offers":"H",
 "Check it fits what I own":"R","Find a gift":"O","Ask before buying":"O","Check delivery before committing":"O",
 "Choose a variant":"P","Add engraving":"O","Review the basket":"R","Enter the address":"O","Choose delivery speed":"P",
 "Use a discount code":"H","Clean and care":"W","Service and maintain":"W","Repair under warranty":"W","Restore or value something old":"W","Fix damage myself":"R","Find out what went wrong":"W","Send it to the brand for repair":"W","Buy spares":"W","Learn to use it":"W","Check out as a guest":"O","Pay":"P","Get confirmation":"O","Reorder":"P",
}

# Accessibility layer (the author's coding): D digital (site, checkout, documents online), P product (the item, its
# controls and instructions), S service and place (shop, delivery, customer service, alternative formats), N not about access.
_ACC = {6: "P", 15: "P", 17: "P", 26: "P", 27: "P", 67: "P",
        53: "D", 61: "D", 62: "D", 83: "D", 96: "D",
        49: "S", 63: "S", 84: "S", 97: "S", 98: "S", 99: "S", 100: "S"}
ACC = [_ACC.get(i, "N") for i in range(len(LARKHOB))]

# The questions each journey step is there to answer, in a customer's words. Generic on purpose:
# written for the step, not copied from any need, so matching stays a fair test.
STEP_QUESTIONS = {
 "Check what it can do": "Will it do the job I have in mind? What can it handle, and what can't it?",
 "Get told when it's back": "Will it come back in stock? Can you tell me when it does? Has it been discontinued?",
 "Change or cancel an order": "Can I change or cancel my order? How long do I have to cancel?",
 "Learn from guides and articles": "Is there a guide to help me get better at this? Where do I start?",
 "Get safety advice": "Is it still safe to use? What should I do now?",
 "Work out what I actually need": "What kind of product do I need for this job? Where do I start?",
 "Search for it": "Do you sell something that does this? Can I find it by describing it?",
 "Browse a category": "What is in this range? What are my options?",
 "See what is new and popular": "What is new? What are other people buying?",
 "Compare options": "What is the difference between these models? Which one is better for me?",
 "Check size and weight": "How big and how heavy is it? Will it fit the space I have?",
 "Check materials and safety": "What is it made of? Is the coating or plastic safe? How hot can it go?",
 "Read reviews": "What do other owners think of it after using it?",
 "Check price and offers": "How much is it? Is it on sale, and is the offer real?",
 "Check it fits what I own": "Will it work with my cooker, machine or other kit?",
 "Find a gift": "What would make a good present within my budget?",
 "Ask before buying": "Can I ask someone at the shop a question before I buy?",
 "Check delivery before committing": "How much is delivery and when will it arrive?",
 "Choose a variant": "Which colour, size or model should I pick, and is it in stock?",
 "Add engraving": "Can I add a name or message, and see it before I pay?",
 "Review the basket": "Is my order right before I pay?",
 "Enter the address": "Where should it be delivered, and to whom?",
 "Choose delivery speed": "Which delivery option is fastest or cheapest?",
 "Use a discount code": "Why does my code not work? How do I apply it?",
 "Check out as a guest": "Can I buy without creating an account?",
 "Pay": "How can I pay, and is my card safe?",
 "Get confirmation": "Has my order gone through? What did I order?",
 "Track the delivery": "Where is my parcel? Why has it not arrived?",
 "Unbox and set up": "How do I set it up the first time?",
 "Learn to use it": "How do I use it properly? Is there a guide or a video?",
 "Clean and care": "How do I clean it and look after it so it lasts?",
 "Service and maintain": "How do I descale, season or service it?",
 "Get help": "Something is wrong. Who can help me?",
 "Return for a refund": "How do I send it back and get my money?",
 "Exchange it": "Can I swap it for a different size or colour?",
 "Repair under warranty": "Is this covered by the guarantee? Will you repair or replace it?",
 "Find out what went wrong": "Why is it doing this? Is it normal, or is it faulty?",
 "Fix damage myself": "Can I fix this myself, and what do I need to buy?",
 "Send it to the brand for repair": "Can you repair it for me, and how much and how long?",
 "Restore or value something old": "Can this old one be restored or valued?",
 "Buy spares": "Can I buy a replacement part for it?",
 "Reorder": "Can I buy the same one again quickly?",
 "Recycle it": "How do I get rid of it safely or recycle it?",
}

# Researcher overrides: need index -> (verdict, step title or "", note). Verdict is "answers", "partly" or "none".
# Paste the output of "Copy overrides" on the page here. Applied after the judge, shown as the researcher's call.
OVERRIDES = {
    # Larkhob Atelier: researcher calls (the small judge was too generous on luxury needs)
    101: ("none", "", "No step says how big the edition is or how batches are numbered.", "Check edition size and batches"),
    102: ("partly", "Check it fits what I own", "Fit is covered; making a pan to a custom size is not.", "Order a custom size"),
    103: ("partly", "Ask before buying", "The wait can be asked about; seeing and touching the finish in a shop is not offered.", "Try the finish in a shop"),
    104: ("none", "", "Asking a question is not booking a private viewing.", "Book a private viewing"),
    105: ("none", "", "No step explains that hand-finished pieces vary, or lets the shopper see the finish.", "Try the finish in a shop"),
    106: ("partly", "Find a gift", "Gift ideas are covered; commission wrapping and a handwritten card are not.", "Arrange gift wrapping and a card"),
    107: ("none", "", "Checkout covers normal payment, not a deposit or what happens if a commission is cancelled.", "Pay a deposit and know the terms"),
    108: ("partly", "Add engraving", "The engraving can be previewed; the finish cannot, online or in a shop.", "Preview finishes online or in a shop"),
    109: ("partly", "Repair under warranty", "Warranty is covered; a certificate and registering it in an account are not.", "Register it with its certificate"),
    110: ("partly", "Repair under warranty", "Warranty replaces it, but not from the same numbered edition.", "Replace from the same edition"),
    111: ("partly", "Restore or value something old", "Valuation exists for older pieces, not for a new Atelier set or insurance.", "Get a valuation for insurance"),
    112: ("partly", "Service and maintain", "Servicing exists; no promise that parts will last twenty years.", "Check how long parts are kept"),
}


# Ten needs for the "Check the judge" exercise on the page, chosen by the researcher (indexes into NEEDS)
CALIB = [1, 93, 15, 17, 99, 22, 21, 8, 98, 64]
