# Resource Definitions
RESOURCES_DATA = [
    {"id": "gold", "name": "Gold", "initial": 0, "cap": None},
    {"id": "wood", "name": "Wood", "initial": 0, "cap": 1000},
    {"id": "stone", "name": "Stone", "initial": 0, "cap": 500},
    {"id": "mana", "name": "Mana", "initial": 0, "cap": 100},
    {"id": "science", "name": "Science", "initial": 0, "cap": None},
]

# Building Definitions
# A massive list to give the feel of depth
BUILDINGS_DATA = [
    {
        "id": "beggar",
        "name": "Beggar",
        "desc": "Ask for spare change.",
        "cost": {"gold": 10},
        "scale": 1.15,
        "prod": {"gold": 1}
    },
    {
        "id": "woodcutter",
        "name": "Woodcutter Hut",
        "desc": "Chops trees for wood.",
        "cost": {"gold": 50},
        "scale": 1.15,
        "prod": {"wood": 1}
    },
    {
        "id": "stone_quarry",
        "name": "Stone Quarry",
        "desc": "Mines stone from the earth.",
        "cost": {"gold": 100, "wood": 50},
        "scale": 1.2,
        "prod": {"stone": 0.5}
    },
    {
        "id": "market_stall",
        "name": "Market Stall",
        "desc": "Sells goods for profit.",
        "cost": {"wood": 100, "stone": 20},
        "scale": 1.15,
        "prod": {"gold": 5}
    },
    {
        "id": "alchemist_lab",
        "name": "Alchemist Lab",
        "desc": "Transmutes base metals and studies mana.",
        "cost": {"gold": 500, "stone": 200},
        "scale": 1.25,
        "prod": {"mana": 0.2, "science": 0.1}
    },
    {
        "id": "wizard_tower",
        "name": "Wizard Tower",
        "desc": "A focus for magical energy.",
        "cost": {"gold": 2000, "stone": 1000, "mana": 50},
        "scale": 1.3,
        "prod": {"mana": 1.0}
    },
    {
        "id": "university",
        "name": "University",
        "desc": "A place of higher learning.",
        "cost": {"gold": 5000, "wood": 2000, "stone": 2000},
        "scale": 1.2,
        "prod": {"science": 1.5}
    },
    {
        "id": "bank",
        "name": "Bank",
        "desc": "Generates interest on your gold.",
        "cost": {"gold": 10000, "stone": 5000},
        "scale": 1.4,
        "prod": {"gold": 50}
    },
     {
        "id": "mine_deep",
        "name": "Deep Borehole",
        "desc": "Digs deep for precious minerals.",
        "cost": {"gold": 50000, "science": 1000},
        "scale": 1.5,
        "prod": {"stone": 20, "gold": 100}
    },
    {
        "id": "mana_siphon",
        "name": "Mana Siphon",
        "desc": "Draws mana directly from the ley lines.",
        "cost": {"gold": 200000, "science": 5000, "mana": 1000},
        "scale": 1.6,
        "prod": {"mana": 10}
    }
]

# Upgrades
UPGRADES_DATA = [
    {
        "id": "copper_tools",
        "name": "Copper Tools",
        "desc": "Double production of Beggars and Woodcutters.",
        "cost": {"gold": 500},
        "type": "multiplier_building_group", # simplified implementation later
        "value": 2.0,
        "target": ["beggar", "woodcutter"]
    },
    {
        "id": "stone_cutting",
        "name": "Advanced Stone Cutting",
        "desc": "Quarries are 50% more efficient.",
        "cost": {"gold": 1000, "wood": 500},
        "type": "multiplier_building",
        "value": 1.5,
        "target": "stone_quarry"
    },
    {
        "id": "trade_routes",
        "name": "Trade Routes",
        "desc": "Market Stalls produce 3x gold.",
        "cost": {"gold": 5000},
        "type": "multiplier_building",
        "value": 3.0,
        "target": "market_stall"
    }
]
