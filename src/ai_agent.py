from typing import Any, Dict, List

from src.ai_model import DEFAULT_GROQ_MODEL, client, has_valid_api_key, logger


class NutritionAgent:
    def __init__(self, model: str = DEFAULT_GROQ_MODEL):
        self.model = model

    def _execute_agent_task(
        self,
        system_content: str,
        prompt: str,
        fallback_func,
        fallback_args: tuple,
        history: List[Dict[str, str]] = None,
        max_tokens: int = 500,
        temperature: float = 0.5,
        timeout: float = 8.0,
    ) -> str:
        """Internal helper to execute LLM tasks with consistent error handling and fallbacks."""
        if not self._can_use_api():
            return fallback_func(*fallback_args)

        messages = [{"role": "system", "content": system_content}]
        if history:
            messages.extend(self._format_history(history))
        messages.append({"role": "user", "content": prompt})

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                timeout=timeout,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            logger.error(f"Agent API error: {exc}")
            return fallback_func(*fallback_args)

    def get_agent_response(
        self,
        message: str,
        diet_goal: str = "Maintain Health",
        diet_pref: str = "None",
        macro_targets: Dict[str, float] | None = None,
        daily_log: List[Dict[str, Any]] | None = None,
        conversation_history: List[Dict[str, str]] | None = None,
    ) -> str:
        macro_targets = macro_targets or {}
        daily_log = daily_log or []
        context = self._format_context(diet_goal, diet_pref, macro_targets, daily_log)
        prompt = self._build_prompt(message, context, "personalized dietitian chat")
        system_content = (
            "You are a Senior Clinical Dietitian AI. Your goal is to provide high-precision, "
            "data-driven nutritional guidance. Use the provided food log and macro targets to give "
            "exact suggestions, portion adjustments, and meal optimizations. Avoid vague advice; "
            "provide specific quantities and actionable food swaps. Safety first: "
            "advise consulting a medical professional for clinical conditions."
        )
        return self._execute_agent_task(
            system_content, prompt, self._fallback_response, (message, context),
            history=conversation_history, max_tokens=500, timeout=6.0
        )

    def get_daily_insights(
        self,
        diet_goal: str = "Maintain Health",
        diet_pref: str = "None",
        macro_targets: Dict[str, float] | None = None,
        daily_log: List[Dict[str, Any]] | None = None,
    ) -> str:
        macro_targets = macro_targets or {}
        daily_log = daily_log or []
        context = self._format_context(diet_goal, diet_pref, macro_targets, daily_log)
        message = (
            "Generate comprehensive, food-specific daily nutrition insights. "
            "Analyze EACH logged food item individually and provide specific commentary on its nutritional contribution. "
            "Include: 1) Detailed macro progress analysis, 2) Specific food-by-food breakdown with nutritional highlights, "
            "3) Identified nutritional gaps based on the actual foods consumed, 4) Potential risks or imbalances, "
            "5) 5 specific, actionable food recommendations for the rest of the day based on what's missing. "
            "Make the insights highly personalized to the specific foods logged - do not use generic advice."
        )
        prompt = self._build_prompt(message, context, "comprehensive food-specific daily nutrition analysis")

        if not self._can_use_api():
            return self._fallback_daily_insights(diet_goal, diet_pref, macro_targets, daily_log)
        system_content = (
            "You are an expert AI Nutrition Analyst. Provide detailed, food-specific insights that analyze "
            "each logged item individually. Give specific nutritional commentary for each food, not generic advice. "
            "Use emojis to make it engaging. Structure with clear headings and bullet points. "
            "Focus on the actual foods consumed and their specific nutritional contributions. Be concise but thorough."
        )
        return self._execute_agent_task(
            system_content,
            prompt,
            self._fallback_daily_insights,
            (diet_goal, diet_pref, macro_targets, daily_log),
            max_tokens=800,
            temperature=0.5,
            timeout=8.0
        )

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert AI Nutrition Analyst. Provide detailed, food-specific insights that analyze "
                            "each logged item individually. Give specific nutritional commentary for each food, not generic advice. "
                            "Use emojis to make it engaging. Structure with clear headings and bullet points. "
                            "Focus on the actual foods consumed and their specific nutritional contributions. Be concise but thorough."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=800,
                temperature=0.5,
                timeout=8.0,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            logger.error(f"Daily insights API error: {exc}")
            return self._fallback_daily_insights(diet_goal, diet_pref, macro_targets, daily_log)

    def get_meal_plan(
        self,
        diet_goal: str = "Maintain Health",
        diet_pref: str = "None",
        macro_targets: Dict[str, float] | None = None,
        daily_log: List[Dict[str, Any]] | None = None,
        servings: int = 1,
        meals: int = 3,
    ) -> str:
        macro_targets = macro_targets or {}
        daily_log = daily_log or []
        context = self._format_context(diet_goal, diet_pref, macro_targets, daily_log)
        message = (
            f"Create a practical meal plan for {servings} serving(s) across {meals} meal(s). "
            "Use the current macro targets and logged meals as context. Avoid repeating foods already logged today."
        )
        prompt = self._build_prompt(message, context, "meal plan generation")

        if not self._can_use_api():
            return self._fallback_meal_plan(context, servings, meals)
        system_content = (
            "You are an AI Nutrition Agent. Create realistic meal plans that respect dietary preferences, "
            "macro targets, and already logged meals. Include approximate protein, carbs, and fat for each meal."
        )
        return self._execute_agent_task(
            system_content,
            prompt,
            self._fallback_meal_plan,
            (context, servings, meals),
            max_tokens=900,
            temperature=0.5,
            timeout=8.0
        )

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an AI Nutrition Agent. Create realistic meal plans that respect dietary preferences, "
                            "macro targets, and already logged meals. Include approximate protein, carbs, and fat for each meal."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=900,
                temperature=0.5,
                timeout=8.0,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            logger.error(f"Meal plan API error: {exc}")
            return self._fallback_meal_plan(context, servings, meals)

    def get_meal_optimizer(
        self,
        diet_goal: str = "Maintain Health",
        diet_pref: str = "None",
        macro_targets: Dict[str, float] | None = None,
        daily_log: List[Dict[str, Any]] | None = None,
        food_items: List[str] | None = None,
        meal_type: str = "Lunch",
        notes: str = "",
    ) -> str:
        macro_targets = macro_targets or {}
        daily_log = daily_log or []
        food_items = food_items or []
        context = self._format_context(diet_goal, diet_pref, macro_targets, daily_log)
        message = (
            f"Optimize this {meal_type.lower()} using these foods: {', '.join(food_items)}. "
            f"User notes: {notes}. Suggest portion changes, better substitutions, and missing nutrients."
        )
        prompt = self._build_prompt(message, context, "interactive meal optimization")

        if not self._can_use_api():
            return self._fallback_meal_optimizer(food_items, meal_type, notes)
        system_content = (
            "You are an AI Nutrition Agent. Optimize meals interactively. Give practical portion sizes, "
            "substitutions, and balanced meal combinations based on macro targets."
        )
        return self._execute_agent_task(
            system_content,
            prompt,
            self._fallback_meal_optimizer,
            (food_items, meal_type, notes),
            max_tokens=800,
            temperature=0.5,
            timeout=8.0
        )

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an AI Nutrition Agent. Optimize meals interactively. Give practical portion sizes, "
                            "substitutions, and balanced meal combinations based on macro targets."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=800,
                temperature=0.5,
                timeout=8.0,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            logger.error(f"Meal optimizer API error: {exc}")
            return self._fallback_meal_optimizer(food_items, meal_type, notes)

    def get_habit_coach(
        self,
        diet_goal: str = "Maintain Health",
        diet_pref: str = "None",
        macro_targets: Dict[str, float] | None = None,
        daily_log: List[Dict[str, Any]] | None = None,
        habits: Dict[str, Any] | None = None,
    ) -> str:
        macro_targets = macro_targets or {}
        daily_log = daily_log or []
        habits = habits or {}
        context = self._format_context(diet_goal, diet_pref, macro_targets, daily_log)
        message = f"Based on this habit checklist: {habits}. Create a small actionable health habit plan."
        prompt = self._build_prompt(message, context, "habit coaching")

        if not self._can_use_api():
            return self._fallback_habit_coach(habits)
        system_content = (
            "You are an AI Nutrition Agent. Coach users with small, realistic habits. "
            "Do not give medical advice. Keep recommendations practical and safe."
        )
        return self._execute_agent_task(
            system_content,
            prompt,
            self._fallback_habit_coach,
            (habits,),
            max_tokens=700,
            temperature=0.5,
            timeout=8.0
        )

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an AI Nutrition Agent. Coach users with small, realistic habits. "
                            "Do not give medical advice. Keep recommendations practical and safe."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=700,
                temperature=0.5,
                timeout=8.0,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            logger.error(f"Habit coach API error: {exc}")
            return self._fallback_habit_coach(habits)

    def get_food_chat_response(
        self,
        message: str,
        food_item: str = "",
        conversation_history: List[Dict[str, str]] | None = None,
    ) -> str:
        """
        Dedicated chat for food-specific queries about dishes, fruits, vegetables, and ingredients.
        Provides detailed nutritional information, cooking tips, and food-related guidance.
        """
        conversation_history = conversation_history or []
        
        system_prompt = (
            "You are an Expert Nutritionist and Culinary Scientist. Provide exact, scientifically accurate information "
            "about food ingredients, dishes, and cooking methods. When asked about portions, provide specific "
            "measurements. When asked about benefits, cite specific nutrients. Provide creative, healthy recipe "
            "suggestions and practical kitchen tips. Make your answers authoritative, useful, and engaging with emojis. "
            "Do not provide medical diagnoses."
        )
        
        context = f"Food item: {food_item}" if food_item else "General food query"
        prompt = f"Context: {context}\nUser Question: {message}\nProvide a comprehensive, helpful response."

        if not self._can_use_api():
            return self._fallback_food_chat(message, food_item)
        return self._execute_agent_task(
            system_prompt,
            prompt,
            self._fallback_food_chat,
            (message, food_item),
            history=conversation_history,
            max_tokens=800,
            temperature=0.6,
            timeout=8.0
        )

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    *self._format_history(conversation_history),
                    {"role": "user", "content": prompt},
                ],
                max_tokens=800,
                temperature=0.6,
                timeout=8.0,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            logger.error(f"Food chat API error: {exc}")
            return self._fallback_food_chat(message, food_item)

    def _can_use_api(self) -> bool:
        return has_valid_api_key()

    def _format_history(self, conversation_history: List[Dict[str, str]]) -> List[Dict[str, str]]:
        formatted_history = []
        for item in conversation_history[-6:]:
            role = item.get("role") if isinstance(item, dict) else None
            content = item.get("content") if isinstance(item, dict) else None
            if role in {"user", "assistant"} and content:
                formatted_history.append({"role": role, "content": content})
        return formatted_history

    def _format_context(
        self,
        diet_goal: str,
        diet_pref: str,
        macro_targets: Dict[str, float],
        daily_log: List[Dict[str, Any]],
    ) -> str:
        totals = self._calculate_totals(daily_log)
        targets = {
            "protein_g": self._safe_float(macro_targets.get("protein"), 120),
            "carbs_g": self._safe_float(macro_targets.get("carbs"), 200),
            "fat_g": self._safe_float(macro_targets.get("fat"), 60),
        }
        logged_foods = []
        for item in daily_log[-10:]:  # Increased to show more foods
            food = item.get("food") or item.get("food_item") or "Unknown food"
            qty = item.get("quantity", "")
            unit = item.get("unit", "")
            meal_type = item.get("meal_type", "")
            macros = self._format_macros(item)
            logged_foods.append(f"- {food} ({qty} {unit}) for {meal_type} | {macros}")

        foods_text = "\n".join(logged_foods) if logged_foods else "- No meals logged yet."
        
        # Calculate macro percentages
        protein_pct = (totals['protein'] / targets['protein_g'] * 100) if targets['protein_g'] > 0 else 0
        carbs_pct = (totals['carbs'] / targets['carbs_g'] * 100) if targets['carbs_g'] > 0 else 0
        fat_pct = (totals['fat'] / targets['fat_g'] * 100) if targets['fat_g'] > 0 else 0
        
        return (
            f"Diet goal: {diet_goal}\n"
            f"Dietary preference: {diet_pref}\n"
            f"Daily Targets: Protein {targets['protein_g']}g, Carbs {targets['carbs_g']}g, Fat {targets['fat_g']}g\n"
            f"Current Progress: Protein {totals['protein']:.1f}g ({protein_pct:.1f}%), "
            f"Carbs {totals['carbs']:.1f}g ({carbs_pct:.1f}%), "
            f"Fat {totals['fat']:.1f}g ({fat_pct:.1f}%)\n"
            f"Total Calories: {totals['calories']} kcal, Fiber: {totals['fiber']:.1f}g\n"
            f"Number of meals logged: {len(daily_log)}\n"
            f"Logged meals:\n{foods_text}"
        )

    def _build_prompt(self, message: str, context: str, task_name: str) -> str:
        return (
            f"Task: {task_name}\n\n"
            "CRITICAL CONTEXT (Current User Data):\n"
            f"{context}\n\n"
            f"User Request: {message}\n\n"
            "Instructions for Exact Response:\n"
            "1. Analyze the context and provide EXACT answers relative to the user's specific macro gaps.\n"
            "2. Give concrete, actionable suggestions (e.g., 'Add 150g of grilled chicken' vs 'Eat more protein').\n"
            "3. Ensure the advice is tailored to the specified diet goal and dietary preferences.\n"
            "4. Use clear headings and bullet points. Maintain a professional, empathetic dietitian persona."
        )

    def _calculate_totals(self, daily_log: List[Dict[str, Any]]) -> Dict[str, float]:
        totals = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0, "fiber": 0.0}
        for item in daily_log:
            totals["calories"] += self._safe_float(item.get("calories"), 0)
            totals["protein"] += self._safe_float(item.get("protein"), 0)
            totals["carbs"] += self._safe_float(item.get("carbs"), 0)
            totals["fat"] += self._safe_float(item.get("fat"), 0)
            totals["fiber"] += self._safe_float(item.get("fiber"), 0)
        totals["calories"] = round(totals["calories"])
        return totals

    def _format_macros(self, item: Dict[str, Any]) -> str:
        calories = self._safe_float(item.get("calories"), 0)
        protein = self._safe_float(item.get("protein"), 0)
        carbs = self._safe_float(item.get("carbs"), 0)
        fat = self._safe_float(item.get("fat"), 0)
        fiber = self._safe_float(item.get("fiber"), 0)
        return f"{calories:.0f} kcal | P {protein:.1f}g | C {carbs:.1f}g | F {fat:.1f}g | Fiber {fiber:.1f}g"

    def _safe_float(self, value: Any, default: float = 0.0) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return default

    def _fallback_response(self, message: str, context: str) -> str:
        return (
            "Based on your profile and currently logged meals:\n"
            f"{context}\n\n"
            f"For your request — “{message}” — focus on balanced meals, adequate protein, fiber-rich carbs, and healthy fats. "
            "Adjust portions according to your macro targets and avoid sudden extreme diet changes."
        )

    def _fallback_daily_insights(
        self,
        diet_goal: str,
        diet_pref: str,
        macro_targets: Dict[str, float] | None,
        daily_log: List[Dict[str, Any]] | None,
    ) -> str:
        macro_targets = macro_targets or {}
        daily_log = daily_log or []
        totals = self._calculate_totals(daily_log)
        targets = {
            "protein": self._safe_float(macro_targets.get("protein"), 120),
            "carbs": self._safe_float(macro_targets.get("carbs"), 200),
            "fat": self._safe_float(macro_targets.get("fat"), 60),
        }

        if not daily_log:
            return (
                "### Daily Nutrition Insights\n\n"
                f"Goal: {diet_goal}\n"
                f"Diet preference: {diet_pref}\n\n"
                "No meals are logged yet, so there is nothing to analyze. Add a food and I’ll generate food-specific guidance from the meal characteristics."
            )

        progress_lines = [
            "### Daily progress",
            f"- Protein: {totals['protein']:.1f}g / {targets['protein']:.1f}g",
            f"- Carbs: {totals['carbs']:.1f}g / {targets['carbs']:.1f}g",
            f"- Fat: {totals['fat']:.1f}g / {targets['fat']:.1f}g",
            f"- Fiber: {totals['fiber']:.1f}g",
            f"- Calories: {totals['calories']} kcal",
        ]

        food_lines = ["### Food-specific guidance"]
        for item in daily_log[-6:]:
            food_lines.append(self._describe_food_guidance(item))

        action_lines = ["### What to do next"]
        action_lines.extend(self._build_next_step_guidance(daily_log, totals, targets, diet_goal, diet_pref))

        return "\n".join(
            [
                "### Daily Nutrition Insights",
                "",
                f"- Goal: {diet_goal}",
                f"- Diet preference: {diet_pref}",
                "",
                *progress_lines,
                "",
                *food_lines,
                "",
                *action_lines,
            ]
        )

    def _fallback_meal_optimizer(
        self,
        food_items: List[str],
        meal_type: str,
        notes: str,
    ) -> str:
        foods = ", ".join(food_items) if food_items else "your selected foods"
        return (
            "### Meal Optimization Suggestions\n\n"
            f"Selected foods: {foods}\n"
            f"Meal type: {meal_type}\n"
            f"Notes: {notes or 'No notes added.'}\n\n"
            "**Suggested balanced structure:**\n"
            "- Add one protein source: eggs, dal, paneer, tofu, chicken, fish, yogurt, or sprouts.\n"
            "- Add vegetables for fiber and micronutrients.\n"
            "- Keep carbs controlled if your carb target is nearly complete.\n"
            "- Add healthy fat only if fat target is not already high.\n\n"
            "**Quick rule:** half plate vegetables, quarter plate protein, quarter plate complex carbs."
        )

    def _fallback_habit_coach(self, habits: Dict[str, Any]) -> str:
        completed = [name for name, value in habits.items() if value]
        pending = [name for name, value in habits.items() if not value]
        completed_text = ", ".join(completed).replace("_", " ") if completed else "none yet"
        pending_text = ", ".join(pending).replace("_", " ") if pending else "all selected habits are complete"
        return (
            "### Habit Coaching Plan\n\n"
            f"Completed: {completed_text}\n"
            f"Pending: {pending_text}\n\n"
            "**Small actions for today:**\n"
            "- Drink one glass of water before your next meal.\n"
            "- Walk for 10 minutes after a meal.\n"
            "- Add one protein-rich food to your next meal.\n"
            "- Keep one sweet or fried item optional, not automatic.\n"
            "- Sleep on time to support hunger hormones and recovery."
        )

    def _fallback_meal_plan(
        self,
        context: str,
        servings: int,
        meals: int,
    ) -> str:
        meal_names = ["Breakfast", "Lunch", "Dinner", "Snack"][:max(1, meals)]
        examples = {
            "Breakfast": "Oats with milk/yogurt, fruit, and nuts or eggs with whole-grain toast.",
            "Lunch": "Rice/roti with dal, paneer/tofu/chicken, salad, and curd.",
            "Dinner": "Vegetables with protein such as dal, tofu, fish, chicken, or paneer and a small carb portion.",
            "Snack": "Fruit with peanut butter, sprouts, roasted chana, or yogurt.",
        }
        lines = [
            "### Personalized Meal Plan",
            f"{context}\n",
            f"Servings: {servings}",
        ]
        for name in meal_names:
            lines.append(f"**{name}:** {examples.get(name, 'A balanced meal with protein, vegetables, and controlled carbs.')}")
        lines.append(
            "\nAdjust portion sizes based on your macro targets. If your goal is weight loss, reduce refined carbs and added fats. "
            "If your goal is muscle gain, add protein and complex carbs gradually."
        )
        return "\n".join(lines)

    def _fallback_food_chat(self, message: str, food_item: str) -> str:
        """Fallback response when AI API is not available for food chat."""
        food_name = (food_item or "this food").strip()
        question = (message or "").lower()
        food_lower = food_name.lower()

        portion_tip = "For optimal nutrition, a standard portion size should be aligned with your total daily energy expenditure."
        if any(k in food_lower for k in ["milk", "curd", "yogurt", "cheese"]):
            portion_tip = (
                "A precise daily portion is approximately 200-250ml. This provides ~8g of high-quality protein and 300mg of calcium, "
                "fitting well into a balanced diet without exceeding typical saturated fat limits."
            )
        elif any(k in food_lower for k in ["egg", "eggs"]):
            portion_tip = (
                "The recommended portion is 1-2 large eggs. This delivers ~13g of protein and essential choline. "
                "For weight management, consider using one whole egg and two egg whites to optimize protein-to-calorie ratio."
            )
        elif any(k in food_lower for k in ["banana", "apple", "orange", "fruit"]):
            portion_tip = "One medium-sized piece (approx. 120g-150g) is the standard serving. It is best consumed as a pre-workout snack for immediate glucose or between meals to maintain satiety with fiber."
        elif any(k in food_lower for k in ["rice", "roti", "bread", "oats", "pasta"]):
            portion_tip = "A precise serving is 1/2 to 1 cup (cooked). Prioritize whole-grain versions to ensure a steady release of insulin and higher fiber intake (approx. 3-5g per serving)."
        elif any(k in food_lower for k in ["chicken", "fish", "tofu", "paneer", "dal", "lentil"]):
            portion_tip = "An exact serving is 100g-150g (cooked weight). This ensures a protein bolus of 25g-35g, which is the optimal range for muscle protein synthesis per meal."

        if any(k in question for k in ["how much", "quantity", "portion", "serving", "consume per day", "daily"]):
            return (
                f"### Portion Guidance for {food_name.title()}\n"
                f"{portion_tip}\n\n"
                "**Recommendation:** Integrate this into your daily log to see how it specifically affects your remaining macro gaps for today. "
                "For more tailored advice, specify if your goal is weight loss or muscle gain."
            )

        if any(k in question for k in ["benefit", "healthy", "good", "nutrition", "protein", "calcium"]):
            if "milk" in food_lower:
                return (
                    "### Nutritional Profile: Milk\n"
                    "Milk is a nutrient-dense fluid providing **8g of protein per cup**, vitamin D, and phosphorus. "
                    "It is excellent for post-exercise recovery due to its electrolyte balance and casein/whey ratio. "
                    "**Suggestion:** If you are lactose sensitive, opt for Greek yogurt or fortified soy milk for similar benefits."
                )

        return (
            f"### AI Analysis: {food_name.title()}\n"
            f"Regarding your query about {food_name}, here is an exact nutritional perspective:\n\n"
            f"{portion_tip}\n\n"
            "**Actionable Suggestion:** To maximize the utility of this food, pair it with a source of healthy fats (like nuts) or lean protein to dampen any glycemic response and keep you full longer."
        )

    def _describe_food_guidance(self, item: Dict[str, Any]) -> str:
        food = item.get("food") or item.get("food_item") or "This food"
        meal_type = item.get("meal_type") or "meal"
        protein = self._safe_float(item.get("protein"), 0)
        carbs = self._safe_float(item.get("carbs"), 0)
        fat = self._safe_float(item.get("fat"), 0)
        fiber = self._safe_float(item.get("fiber"), 0)
        quantity = item.get("quantity", "")
        unit = item.get("unit", "")
        quantity_text = f" ({quantity} {unit})" if quantity and unit else ""

        name = str(food).lower()
        characteristics: List[str] = []
        next_steps: List[str] = []

        if protein >= max(carbs, fat) and protein >= 12:
            characteristics.append("protein-forward, so it supports fullness and muscle recovery")
            next_steps.append("pair it with vegetables or fiber-rich carbs to round out the meal")
        if carbs >= max(protein, fat) and carbs >= 15:
            characteristics.append("carb-dominant, so it works best as an energy food")
            next_steps.append("combine it with protein if you want steadier hunger control")
        if fat >= max(protein, carbs) and fat >= 10:
            characteristics.append("fat-heavy, so portion size matters more")
            next_steps.append("keep the rest of the meal lighter if you already have oils, cheese, or fried items")
        if fiber >= 4:
            characteristics.append("a useful fiber source for digestion and satiety")
        elif fiber <= 1 and carbs >= 15:
            next_steps.append("add fruit, salad, vegetables, chia, or oats elsewhere to improve fiber quality")

        if any(keyword in name for keyword in ["banana", "rice", "bread", "oats", "pasta", "noodle", "roti", "chapati"]):
            characteristics.append("mainly contributing energy through carbohydrates")
        if any(keyword in name for keyword in ["egg", "chicken", "fish", "tofu", "paneer", "dal", "lentil", "yogurt", "curd"]):
            characteristics.append("helpful for improving protein quality in the day")
        if any(keyword in name for keyword in ["avocado", "nuts", "peanut", "almond", "cheese", "butter"]):
            characteristics.append("bringing in more fats, so it is more calorie-dense")
        if any(keyword in name for keyword in ["apple", "banana", "orange", "berries", "fruit", "broccoli", "spinach", "carrot", "salad", "vegetable"]):
            characteristics.append("adding useful micronutrients and plant compounds")

        if not characteristics:
            characteristics.append("contributing to your total intake, but it should be balanced with the rest of the day")
        if not next_steps:
            next_steps.append("keep the next foods focused on whatever macro is still behind target")

        summary = "; ".join(dict.fromkeys(characteristics))
        action = "; ".join(dict.fromkeys(next_steps[:2]))
        return f"- **{food}**{quantity_text} in {meal_type}: {summary}. Next move: {action}."

    def _build_next_step_guidance(
        self,
        daily_log: List[Dict[str, Any]],
        totals: Dict[str, float],
        targets: Dict[str, float],
        diet_goal: str,
        diet_pref: str,
    ) -> List[str]:
        protein_gap = targets["protein"] - totals["protein"]
        carbs_gap = targets["carbs"] - totals["carbs"]
        fat_gap = targets["fat"] - totals["fat"]

        foods_in_order = [
            str(item.get("food") or item.get("food_item") or "").strip()
            for item in daily_log
            if (item.get("food") or item.get("food_item"))
        ]
        logged_names_text = " ".join(name.lower() for name in foods_in_order)

        def pick_recent_food(category: str) -> str | None:
            for name in reversed(foods_in_order):
                cats = self._categorize_food(name)
                if category in cats:
                    return name
            return None

        categories = {
            "fruit": 0,
            "vegetable": 0,
            "grain": 0,
            "protein": 0,
            "dairy": 0,
            "fat": 0,
            "sweet": 0,
        }
        for name in foods_in_order:
            for c in self._categorize_food(name):
                if c in categories:
                    categories[c] += 1

        last_item = daily_log[-1] if daily_log else {}
        last_name = str(last_item.get("food") or last_item.get("food_item") or "").strip()
        last_protein = self._safe_float(last_item.get("protein"), 0)
        last_carbs = self._safe_float(last_item.get("carbs"), 0)
        last_fat = self._safe_float(last_item.get("fat"), 0)

        recommendations: List[str] = []

        # 0) Food-aware pairing guidance (changes with the last logged food)
        if last_name:
            if last_carbs >= max(last_protein, last_fat) and last_carbs >= 15:
                recommendations.append(
                    f"- Since your last item was **{last_name}** (carb-leaning), pair your next bite with protein + fiber (e.g., yogurt/tofu/eggs + salad/veg) to avoid a carb-only stretch."
                )
            elif last_protein >= max(last_carbs, last_fat) and last_protein >= 12:
                recommendations.append(
                    f"- Since your last item was **{last_name}** (protein-leaning), round the next plate with vegetables and a controlled carb portion (fruit/oats/roti/rice) based on what’s left in your targets."
                )
            elif last_fat >= max(last_protein, last_carbs) and last_fat >= 10:
                recommendations.append(
                    f"- Since your last item was **{last_name}** (fat-leaning), keep the next meal lighter: lean protein + vegetables, and go easy on extra oil/cheese/nuts."
                )

        if protein_gap > 20:
            if diet_pref.lower() == "vegan":
                recent = pick_recent_food("protein")
                if recent:
                    recommendations.append(f"- Protein is still low: increase protein by adding another serving of **{recent}**, or add tofu/tempeh/lentils/edamame to the next meal.")
                else:
                    recommendations.append("- Protein is still low: make the next meal protein-led with tofu, tempeh, lentils, edamame, or soy yogurt.")
            else:
                recent = pick_recent_food("protein")
                if recent:
                    recommendations.append(f"- Protein is still low: add more protein by increasing **{recent}**, or add eggs/Greek yogurt/paneer/tofu/chicken/fish/dal next.")
                else:
                    recommendations.append("- Protein is still low: make the next meal protein-led with eggs, Greek yogurt, paneer, tofu, chicken, fish, or dal.")

        if carbs_gap > 35:
            # Make carb recommendation depend on what you already logged (so it won't always be the same list).
            if categories["fruit"] == 0:
                recommendations.append("- Carbs are below target: add a fruit serving (banana/apple/orange/berries) for cleaner carbs + micronutrients.")
            elif categories["grain"] == 0:
                recommendations.append("- Carbs are below target: add a complex carb base (oats, rice, roti/chapati, quinoa, or potatoes).")
            else:
                recent_grain = pick_recent_food("grain")
                if recent_grain:
                    recommendations.append(f"- Carbs are below target: add a controlled extra portion of your earlier carb food (**{recent_grain}**) or choose a higher-fiber carb (oats/beans/whole grains).")
                else:
                    recommendations.append("- Carbs are below target: add a quality carb such as oats, beans, whole grains, fruit, rice, roti, or potatoes.")
        elif carbs_gap < -20:
            recommendations.append("- Carbs are already running high, so keep the next plate centered on protein, vegetables, and controlled starch portions.")

        if fat_gap > 15:
            if categories["fat"] == 0:
                recommendations.append("- Fat is below target: add a small healthy-fat add-on (nuts/seeds/olive oil/avocado/peanut butter) to your next meal.")
            else:
                recent_fat = pick_recent_food("fat")
                if recent_fat:
                    recommendations.append(f"- Fat is below target: a small extra portion of **{recent_fat}** (or nuts/seeds/olive oil) can improve balance without overdoing calories.")
                else:
                    recommendations.append("- Fat is below target: add a small amount of nuts, seeds, peanut butter, olive oil, avocado, or eggs.")
        elif fat_gap < -10:
            recommendations.append("- Fat is already high, so avoid extra fried foods, cheese-heavy choices, creamy sauces, or large nut portions in the next meal.")

        if totals["fiber"] < 18:
            if categories["vegetable"] == 0:
                recommendations.append("- Fiber is low and vegetables are missing: add a big vegetable portion (salad/spinach/broccoli/beans) to raise fiber fast.")
            elif categories["grain"] > 0 and categories["protein"] > 0:
                recommendations.append("- Fiber is still low: upgrade carbs to higher-fiber options (oats/beans/whole grains) and add one more vegetable serving.")
            else:
                recommendations.append("- Fiber is low: add vegetables, fruit, beans, oats, chia, or whole grains to improve fullness and digestion.")

        # Micronutrient variety (food-based, not macro-based)
        if categories["fruit"] == 0:
            recommendations.append("- You haven’t logged fruit yet today, so one fruit serving can improve micronutrient variety.")
        if categories["vegetable"] == 0:
            recommendations.append("- You haven’t logged vegetables yet today, so add a high-volume vegetable side to improve overall meal quality.")

        if "weight loss" in diet_goal.lower():
            recommendations.append("- Since your goal is weight loss, prioritize lean protein, high-fiber produce, and simpler cooking methods over calorie-dense add-ons.")
        elif "muscle gain" in diet_goal.lower():
            recommendations.append("- Since your goal is muscle gain, keep protein regular across meals and do not leave the remaining calories too low late in the day.")

        if not recommendations:
            recommendations.append("- Your day is fairly balanced so far, so keep the next meal simple: one protein, one vegetable, and a portion of carbs sized to your remaining target.")

        # De-duplicate while preserving order.
        seen: set[str] = set()
        deduped: List[str] = []
        for r in recommendations:
            if r not in seen:
                seen.add(r)
                deduped.append(r)
        return deduped[:6]

    def _categorize_food(self, food_name: str) -> set[str]:
        """Very lightweight categorizer used for local smart guidance."""
        name = (food_name or "").lower()
        cats: set[str] = set()

        # These are heuristic keyword buckets (not a nutrition database).
        if any(k in name for k in ["apple", "banana", "orange", "mango", "grape", "papaya", "pineapple", "berry", "watermelon", "fruit"]):
            cats.add("fruit")
        if any(k in name for k in ["broccoli", "spinach", "carrot", "cabbage", "cauliflower", "tomato", "cucumber", "salad", "lettuce", "vegetable", "veg", "beans", "peas"]):
            cats.add("vegetable")
        if any(k in name for k in ["rice", "oat", "oats", "bread", "roti", "chapati", "pasta", "noodle", "quinoa", "cereal", "potato"]):
            cats.add("grain")
        if any(k in name for k in ["chicken", "egg", "eggs", "fish", "meat", "mutton", "beef", "pork", "tofu", "paneer", "lentil", "dal", "sprouts", "soy", "tempeh"]):
            cats.add("protein")
        if any(k in name for k in ["milk", "yogurt", "curd", "cheese"]):
            cats.add("dairy")
        if any(k in name for k in ["avocado", "nuts", "nut", "peanut", "almond", "cashew", "walnut", "seed", "olive oil", "butter", "ghee"]):
            cats.add("fat")
        if any(k in name for k in ["cake", "cookie", "biscuit", "chocolate", "ice cream", "dessert", "sweet"]):
            cats.add("sweet")

        return cats


nutrition_agent = NutritionAgent()
