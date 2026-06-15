from typing import Any, Dict, List

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from src.ai_agent import nutrition_agent
from src.ai_model import get_nutrition_info, get_food_extras

app = FastAPI()


def model_to_dict(model: BaseModel) -> Dict[str, Any]:
    if hasattr(model, "model_dump"):
        return model.model_dump()
    return model.dict()


class ChatRequest(BaseModel):
    message: str
    food_context: str
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)


class MacroTargets(BaseModel):
    protein: float = 120.0
    carbs: float = 200.0
    fat: float = 60.0


class AgentRequest(BaseModel):
    message: str
    food_context: str = "general wellness"
    diet_goal: str = "Maintain Health"
    diet_pref: str = "None"
    macro_targets: MacroTargets = Field(default_factory=MacroTargets)
    daily_log: List[Dict[str, Any]] = Field(default_factory=list)
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)


class DailyInsightsRequest(BaseModel):
    diet_goal: str = "Maintain Health"
    diet_pref: str = "None"
    macro_targets: MacroTargets = Field(default_factory=MacroTargets)
    daily_log: List[Dict[str, Any]] = Field(default_factory=list)


class MealPlanRequest(BaseModel):
    diet_goal: str = "Maintain Health"
    diet_pref: str = "None"
    macro_targets: MacroTargets = Field(default_factory=MacroTargets)
    daily_log: List[Dict[str, Any]] = Field(default_factory=list)
    servings: int = Field(default=1, ge=1, le=10)
    meals: int = Field(default=3, ge=1, le=6)


class MealOptimizerRequest(BaseModel):
    diet_goal: str = "Maintain Health"
    diet_pref: str = "None"
    macro_targets: MacroTargets = Field(default_factory=MacroTargets)
    daily_log: List[Dict[str, Any]] = Field(default_factory=list)
    food_items: List[str] = Field(default_factory=list)
    meal_type: str = "Lunch"
    notes: str = ""


class HabitCoachRequest(BaseModel):
    diet_goal: str = "Maintain Health"
    diet_pref: str = "None"
    macro_targets: MacroTargets = Field(default_factory=MacroTargets)
    daily_log: List[Dict[str, Any]] = Field(default_factory=list)
    habits: Dict[str, Any] = Field(default_factory=dict)


class FoodChatRequest(BaseModel):
    message: str
    food_item: str = ""
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)

@app.get("/")
async def root():
    return {"message": "AI-Based Food Nutrition Analyzer is running!"}

@app.get("/analyze/{food_item}")
async def analyze_food(food_item: str, quantity: float = 100.0, unit: str = "g"):
    """
    Get structured nutrition info and AI-generated extras for a food item based on quantity and unit.
    """
    nutrition_text, is_mock = get_nutrition_info(food_item, quantity, unit)
    recipe, fun_fact = get_food_extras(food_item)
    
    structured_response = {
        "food_item": food_item,
        "quantity": quantity,
        "unit": unit,
        "nutrition_analysis": nutrition_text,
        "recipe": recipe,
        "fun_fact": fun_fact,
        "is_mock": is_mock
    }

    return JSONResponse(
        content=structured_response,
        status_code=200
    )

@app.post("/chat")
async def chat_with_ai(request: ChatRequest):
    """
    Compatibility endpoint for the dashboard food chat.
    Routes requests through the richer food-chat assistant so responses stay food-specific.
    """
    reply = nutrition_agent.get_food_chat_response(
        message=request.message,
        food_item=request.food_context,
        conversation_history=request.conversation_history,
    )
    return JSONResponse(content={"reply": reply}, status_code=200)


@app.post("/agent")
async def agent_chat(request: AgentRequest):
    """
    Personalized AI dietitian agent with profile, macro targets, and daily meal context.
    """
    reply = nutrition_agent.get_agent_response(
        message=request.message,
        diet_goal=request.diet_goal,
        diet_pref=request.diet_pref,
        macro_targets=model_to_dict(request.macro_targets),
        daily_log=request.daily_log,
        conversation_history=request.conversation_history,
    )
    return JSONResponse(content={"reply": reply}, status_code=200)


@app.post("/agent/daily-insights")
async def agent_daily_insights(request: DailyInsightsRequest):
    """
    Generate dashboard-level AI insights from the user's logged meals and targets.
    """
    reply = nutrition_agent.get_daily_insights(
        diet_goal=request.diet_goal,
        diet_pref=request.diet_pref,
        macro_targets=model_to_dict(request.macro_targets),
        daily_log=request.daily_log,
    )
    return JSONResponse(content={"reply": reply}, status_code=200)


@app.post("/agent/meal-plan")
async def agent_meal_plan(request: MealPlanRequest):
    """
    Generate a goal-aware meal plan while considering already logged meals.
    """
    reply = nutrition_agent.get_meal_plan(
        diet_goal=request.diet_goal,
        diet_pref=request.diet_pref,
        macro_targets=model_to_dict(request.macro_targets),
        daily_log=request.daily_log,
        servings=request.servings,
        meals=request.meals,
    )
    return JSONResponse(content={"reply": reply}, status_code=200)


@app.post("/agent/meal-optimizer")
async def agent_meal_optimizer(request: MealOptimizerRequest):
    """
    Optimize a specific meal interactively based on selected foods and current goals.
    """
    reply = nutrition_agent.get_meal_optimizer(
        diet_goal=request.diet_goal,
        diet_pref=request.diet_pref,
        macro_targets=model_to_dict(request.macro_targets),
        daily_log=request.daily_log,
        food_items=request.food_items,
        meal_type=request.meal_type,
        notes=request.notes,
    )
    return JSONResponse(content={"reply": reply}, status_code=200)


@app.post("/agent/habit-coach")
async def agent_habit_coach(request: HabitCoachRequest):
    """
    Provide small habit coaching based on user-selected daily habits.
    """
    reply = nutrition_agent.get_habit_coach(
        diet_goal=request.diet_goal,
        diet_pref=request.diet_pref,
        macro_targets=model_to_dict(request.macro_targets),
        daily_log=request.daily_log,
        habits=request.habits,
    )
    return JSONResponse(content={"reply": reply}, status_code=200)


@app.post("/food-chat")
async def food_chat(request: FoodChatRequest):
    """
    Dedicated AI chat for food-specific queries about dishes, fruits, vegetables, and ingredients.
    """
    reply = nutrition_agent.get_food_chat_response(
        message=request.message,
        food_item=request.food_item,
        conversation_history=request.conversation_history,
    )
    return JSONResponse(content={"reply": reply}, status_code=200)
