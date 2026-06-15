import os
import openai
import re
from dotenv import load_dotenv
from loguru import logger

#load environmental variables
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if api_key:
    os.environ["OPENAI_API_KEY"] = api_key

DEFAULT_GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
PLACEHOLDER_API_KEYS = {
    "",
    "your_groq_api_key_here",
    "your_actual_groq_api_key_here",
}

logger.add("logs/app.log", rotation="10 MB")

# Configure Groq client
client = openai.OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# Simple in-memory cache for nutrition data
nutrition_cache = {}


def has_valid_api_key() -> bool:
    return bool(api_key and len(api_key.strip()) >= 20 and api_key.strip() not in PLACEHOLDER_API_KEYS)

# Build index (disabled for now - using direct API calls)
def build_food_index(data_path: str = "data"):
    return None
    
# Ask question from index (disabled for now - using direct API calls)
def query_nutrition_knowledge(question: str) -> str:
    return "Knowledge base query feature is currently disabled. Using direct API calls instead."
    
MOCK_NUTRITION = {
    "banana": (
        "A medium-sized banana, approximately 7 inches long, typically weighs about 118 grams "
        "and provides the following nutritional content:\n"
        "- Protein: 1.3 g\n"
        "- Fat: 0.3 g\n"
        "- Carbohydrates: 27 g\n"
        "- Fiber: 3.1 g\n\n"
        "Bananas are famous for their potassium count and are rich in vitamin B6."
    ),
    "oats": (
        "A 100g serving of raw oats provides a dense source of nutrients, including fiber and complex carbohydrates:\n"
        "- Protein: 16.9 g\n"
        "- Fat: 6.9 g\n"
        "- Carbohydrates: 66 g\n"
        "- Fiber: 10.6 g\n\n"
        "Oats are high in beta-glucan fiber, helping lower cholesterol."
    ),
    "eggs": (
        "Two large whole boiled eggs (about 100g) offer highly bioavailable protein and essential fats:\n"
        "- Protein: 13 g\n"
        "- Fat: 11 g\n"
        "- Carbohydrates: 1.1 g\n"
        "- Fiber: 0 g\n\n"
        "Eggs are rich in choline, vitamin D, and high-quality protein."
    ),
    "apple": (
        "A medium-sized apple (about 200g) provides essential nutrients and fiber:\n"
        "- Protein: 0.5 g\n"
        "- Fat: 0.3 g\n"
        "- Carbohydrates: 25 g\n"
        "- Fiber: 4.4 g\n\n"
        "Apples are rich in antioxidants, vitamin C, and dietary fiber."
    ),
    "chicken": (
        "A 100g serving of cooked chicken breast provides lean protein:\n"
        "- Protein: 31 g\n"
        "- Fat: 3.6 g\n"
        "- Carbohydrates: 0 g\n"
        "- Fiber: 0 g\n\n"
        "Chicken breast is an excellent source of lean protein and B vitamins."
    ),
    "rice": (
        "A 100g serving of cooked white rice provides energy-rich carbohydrates:\n"
        "- Protein: 2.7 g\n"
        "- Fat: 0.3 g\n"
        "- Carbohydrates: 28 g\n"
        "- Fiber: 0.4 g\n\n"
        "Rice is a staple carbohydrate source providing quick energy."
    ),
    "bread": (
        "A slice of whole wheat bread (about 30g) provides fiber and nutrients:\n"
        "- Protein: 4 g\n"
        "- Fat: 1.1 g\n"
        "- Carbohydrates: 13 g\n"
        "- Fiber: 1.9 g\n\n"
        "Whole wheat bread contains fiber, B vitamins, and minerals."
    ),
    "milk": (
        "A cup of whole milk (240ml) provides calcium and protein:\n"
        "- Protein: 8 g\n"
        "- Fat: 8 g\n"
        "- Carbohydrates: 12 g\n"
        "- Fiber: 0 g\n\n"
        "Milk is rich in calcium, vitamin D, and high-quality protein."
    )
}

ESTIMATE_KEYWORDS = {
    "fruit": {
        "keywords": ["apple", "banana", "orange", "mango", "grape", "papaya", "pineapple", "pear", "watermelon"],
        "protein": 1.0,
        "fat": 0.4,
        "carbohydrates": 18.0,
        "fiber": 3.0,
        "note": "This looks like a fruit and is usually rich in natural sugars, water, vitamins, and fiber."
    },
    "vegetable": {
        "keywords": ["broccoli", "spinach", "carrot", "cabbage", "cauliflower", "tomato", "cucumber", "beans", "peas"],
        "protein": 2.5,
        "fat": 0.4,
        "carbohydrates": 7.0,
        "fiber": 3.0,
        "note": "This looks like a vegetable and is generally light in calories while providing fiber and micronutrients."
    },
    "grain": {
        "keywords": ["rice", "oats", "bread", "roti", "chapati", "pasta", "noodle", "quinoa", "cereal"],
        "protein": 5.0,
        "fat": 2.0,
        "carbohydrates": 28.0,
        "fiber": 2.5,
        "note": "This looks like a grain-based food and is mainly a source of carbohydrates for energy."
    },
    "protein": {
        "keywords": ["chicken", "egg", "fish", "meat", "mutton", "beef", "pork", "tofu", "paneer", "lentil", "dal"],
        "protein": 18.0,
        "fat": 8.0,
        "carbohydrates": 4.0,
        "fiber": 1.0,
        "note": "This looks like a protein-rich food and typically contributes more protein than carbohydrates."
    },
    "dairy": {
        "keywords": ["milk", "yogurt", "curd", "cheese", "butter"],
        "protein": 8.0,
        "fat": 7.0,
        "carbohydrates": 10.0,
        "fiber": 0.0,
        "note": "This looks like a dairy product and generally provides protein, fat, and calcium."
    },
    "nuts": {
        "keywords": ["almond", "peanut", "cashew", "walnut", "pistachio", "nut"],
        "protein": 20.0,
        "fat": 50.0,
        "carbohydrates": 20.0,
        "fiber": 10.0,
        "note": "This looks like a nut or seed food and is usually dense in healthy fats and calories."
    },
    "sweet": {
        "keywords": ["cake", "cookie", "biscuit", "chocolate", "ice cream", "sweet", "dessert"],
        "protein": 4.0,
        "fat": 12.0,
        "carbohydrates": 35.0,
        "fiber": 1.0,
        "note": "This looks like a sweet or dessert item and is usually higher in sugar and refined carbohydrates."
    },
    "drink": {
        "keywords": ["juice", "cola", "soda", "drink", "tea", "coffee", "shake", "smoothie"],
        "protein": 1.0,
        "fat": 0.5,
        "carbohydrates": 12.0,
        "fiber": 0.5,
        "note": "This looks like a beverage, so the nutrition can vary a lot depending on sugar, milk, and added ingredients."
    }
}


def format_nutrition_response(food_item: str, protein: float, fat: float, carbohydrates: float, fiber: float, note: str) -> str:
    display_name = food_item.strip().title()
    return (
        f"Here is the estimated nutrition analysis for: {display_name}.\n"
        f"{note}\n"
        f"- Protein: {protein:.1f} g\n"
        f"- Fat: {fat:.1f} g\n"
        f"- Carbohydrates: {carbohydrates:.1f} g\n"
        f"- Fiber: {fiber:.1f} g\n\n"
        "These values are approximate and can change depending on serving size and preparation method."
    )


def estimate_nutrition_info(food_item: str, quantity: float = 100.0, unit: str = "g") -> str:
    """Returns an estimated nutrition string based on basic keyword matching and scales by quantity (grams/ml/units)."""
    food_lower = food_item.lower().strip()
    
    # Base values are typically per 100g or 100ml
    # Format: (protein, fat, carbs, fiber)
    base_values = (5.0, 4.0, 15.0, 2.0)
    
    # Simple category heuristics (per 100g/ml)
    if any(k in food_lower for k in ["apple", "banana", "orange", "berry", "grape", "melon", "fruit"]):
        base_values = (1.0, 0.3, 15.0, 3.0)
    elif any(k in food_lower for k in ["broccoli", "spinach", "carrot", "lettuce", "kale", "veg", "onion", "garlic"]):
        base_values = (2.5, 0.2, 5.0, 3.5)
    elif any(k in food_lower for k in ["rice", "pasta", "bread", "oat", "wheat", "grain", "cereal"]):
        base_values = (8.0, 2.0, 50.0, 4.0)
    elif any(k in food_lower for k in ["chicken", "beef", "pork", "fish", "salmon", "tuna", "meat", "egg", "paneer"]):
        base_values = (25.0, 10.0, 1.0, 0.0)
    elif any(k in food_lower for k in ["milk", "cheese", "yogurt", "butter", "dairy"]):
        base_values = (8.0, 10.0, 5.0, 0.0)
    elif any(k in food_lower for k in ["nut", "almond", "peanut", "walnut", "seed"]):
        base_values = (20.0, 50.0, 20.0, 10.0)
    elif any(k in food_lower for k in ["cake", "cookie", "chocolate", "candy", "sugar", "sweet"]):
        base_values = (4.0, 20.0, 65.0, 2.0)
    elif any(k in food_lower for k in ["water", "coffee", "tea"]):
        base_values = (0.0, 0.0, 0.0, 0.0)

    # Standardize scaling multiplier based on unit type
    if unit in ["g", "ml"]:
        # If grams or ml, base values are per 100 units
        multiplier = quantity / 100.0
    elif unit in ["pieces", "numbers", "cups", "slices"]:
        # Estimate: 1 piece/number/cup/slice roughly equals ~100g for estimation purposes
        multiplier = quantity
    else:
        multiplier = quantity

    p = round(base_values[0] * multiplier, 1)
    f = round(base_values[1] * multiplier, 1)
    c = round(base_values[2] * multiplier, 1)
    fib = round(base_values[3] * multiplier, 1)

    return format_nutrition_response(
        food_item,
        p,
        f,
        c,
        fib,
        f"Based on {quantity} {unit}. A close match was not found in the local nutrition dataset, so this uses a scaled general estimate."
    )

def get_nutrition_info(food_item: str, quantity: float = 100.0, unit: str = "g") -> tuple[str, bool]:
    try:
        food_lower = food_item.lower().strip()
        cache_key = f"{food_lower}_{quantity}_{unit}"
        
        # Check cache first for instant response
        if cache_key in nutrition_cache:
            logger.info(f"Using cached data for {food_item} ({quantity} {unit})")
            return nutrition_cache[cache_key], False
        
        # If no API key or key is placeholder, use generic fallback data immediately
        if not has_valid_api_key():
            logger.warning("No valid API key found, using scaled local estimator")
            estimated_response = estimate_nutrition_info(food_item, quantity, unit)
            nutrition_cache[cache_key] = estimated_response
            return estimated_response, True
        
        # Only try API if we have a valid key
        try:
            prompt = (
                f"Give me detailed nutrition info for: {food_item}, specifically for a portion size of {quantity} {unit}. "
                "You MUST calculate the values for exactly this portion size and unit type. "
                "You MUST include the exact lines (with the exact words and 'g' unit) in your response so the client can parse them:\n"
                "- Protein: <number> g\n"
                "- Fat: <number> g\n"
                "- Carbohydrates: <number> g\n"
                "- Fiber: <number> g\n\n"
                "Format the response beautifully as a medium-sized paragraph description first, followed by a bulleted list of these values."
            )
            
            # Very aggressive timeout and optimization
            response = client.chat.completions.create(
                model=DEFAULT_GROQ_MODEL,
                messages=[
                    {"role": "system", "content": "You are a food nutrition expert. Calculate macros accurately based on the requested weight, volume, or unit count."},
                    {"role":"user", "content": prompt}
                ],
                max_tokens=300,  # Further reduced for speed
                temperature=0.1,  # Even lower for faster responses
                timeout=3.0  # Very aggressive 3-second timeout
            )
            nutrition_data = response.choices[0].message.content
            
            # Cache the result
            nutrition_cache[cache_key] = nutrition_data
            
            logger.info(f"Fetched nutrition data for {food_item} ({quantity} {unit})")
            return nutrition_data, False
            
        except Exception as api_error:
            logger.error(f"API timeout or error: {str(api_error)}, using local estimator")
            estimated_response = estimate_nutrition_info(food_item, quantity, unit)
            nutrition_cache[cache_key] = estimated_response
            return estimated_response, True
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return estimate_nutrition_info(food_item, quantity, unit), True

def get_food_extras(food_item: str) -> tuple[str, str]:
    """Returns a fun recipe and a fun fact about the food."""
    food_lower = food_item.lower().strip()
    
    recipes = {
        "banana": "🍌 **Banana Oat Pancakes**\nMash 1 banana with 1 egg and 1/4 cup oats. Cook on a skillet until golden brown. Serve with a drizzle of honey!",
        "oats": "🥣 **Overnight Berry Oats**\nMix 1/2 cup oats with 1/2 cup almond milk and a handful of berries. Leave in fridge overnight. Enjoy cold!",
        "chicken": "🍗 **Lemon Herb Grilled Chicken**\nMarinate chicken breast in lemon juice, olive oil, and herbs. Grill for 6-8 mins per side.",
        "apple": "🍏 **Cinnamon Apple Slices**\nSlice apple, toss with cinnamon and a touch of peanut butter.",
        "eggs": "🍳 **Avocado Egg Toast**\nMash avocado on whole grain bread, top with two poached eggs and a sprinkle of chili flakes."
    }
    
    facts = {
        "banana": "Bananas are technically berries, while strawberries are not! They also naturally contain a tiny amount of radiation due to potassium-40.",
        "oats": "Oats contain beta-glucan, a unique fiber that acts like a sponge in your gut to soak up cholesterol.",
        "chicken": "Chicken is the most widely consumed meat in the world, providing all 9 essential amino acids.",
        "apple": "Apples float in water because 25% of their volume is actually air!",
        "eggs": "The color of an egg yolk is determined entirely by the hen's diet, not the breed."
    }
    
    default_recipe = f"🥗 **Healthy {food_item.capitalize()} Bowl**\nCombine {food_item.capitalize()} with a base of mixed greens, a serving of complex carbs (like quinoa), and a light vinaigrette dressing for a perfectly balanced meal."
    default_fact = f"Did you know? Incorporating {food_item.capitalize()} into a varied diet contributes to a wider micronutrient intake, boosting your gut microbiome diversity!"
    
    return recipes.get(food_lower, default_recipe), facts.get(food_lower, default_fact)

def get_chat_response(message: str, food_context: str) -> str:
    """Generates a dynamic response using the AI model for dietary questions."""
    try:
        if not has_valid_api_key():
            return f"Based on nutritional principles, {food_context} is a valuable addition to a balanced diet. To give you a more exact recommendation, I would suggest focusing on portion control and pairing it with high-fiber ingredients to optimize your energy levels throughout the day."

        prompt = (
            f"Context: The user is asking about {food_context}.\n"
            f"Question: {message}\n"
            "Instruction: Answer as a friendly, professional AI Dietitian. Use helpful emojis. Keep it concise (2-3 sentences)."
        )

        response = client.chat.completions.create(
            model=DEFAULT_GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a professional dietary assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Chat API error: {e}")
        return "I'm having a bit of trouble connecting to my knowledge base right now. Please try again in a moment!"

                                                
