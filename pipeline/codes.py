# Plain words used in data/input/needs.csv, and the short codes the pipeline and pages use for them.
SHOPPER = {"Product-focused": "P", "Browser": "B", "Researcher": "R", "Bargain hunter": "H", "One-time shopper": "O", "Owner": "W"}
AI_CHAT = {"Search query": "S", "Funneling": "F", "Exploring": "E", "Chiseling": "C", "Expanding": "X", "Pinpointing": "N"}
TIER = {"Mass": "M", "Premium": "P", "Luxury": "L"}
AGENT = {"Agent can act": "A", "Agent helps research": "S", "Shopper keeps it": "K"}
ANSWER = {"With the brand": "B", "Both": "M", "Outside the brand": "X"}
ACCESS = {"Digital": "D", "Product": "P", "Service and place": "S", "Not about access": "N"}
COLUMNS = [("shopper_type", SHOPPER), ("ai_conversation", AI_CHAT), ("price_tier", TIER),
           ("agent_role", AGENT), ("answer_lives", ANSWER)]
back = lambda d: {v: k for k, v in d.items()}
