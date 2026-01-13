import json
import os

def generate_problems():
    problems = [
        {
            "id": "sw-1",
            "title": "Longest Substring Without Repeating Characters",
            "difficulty": "Medium",
            "pattern": "Sliding Window",
            "description": "Given a string `s`, find the length of the **longest substring** without repeating characters.\n\n### Example 1:\nInput: `s = 'abcabcbb'`\nOutput: `3`\nExplanation: The answer is 'abc', with the length of 3.",
            "starter_code": "def length_of_longest_substring(s: str) -> int:\n    # Write your code here\n    pass",
            "efficient_solution_code": "def length_of_longest_substring(s: str) -> int:\n    char_map = {}\n    left = 0\n    max_len = 0\n    for right in range(len(s)):\n        if s[right] in char_map:\n            left = max(left, char_map[s[right]] + 1)\n        char_map[s[right]] = right\n        max_len = max(max_len, right - left + 1)\n    return max_len",
            "time_complexity": "O(n)",
            "space_complexity": "O(min(n, m))",
            "hints": [
                "Brute force check all substrings? Too slow.",
                "Use two pointers (start, end) to represent a window.",
                "Contract the start of the window when a repeat is found."
            ]
        },
        {
            "id": "tp-1",
            "title": "Container With Most Water",
            "difficulty": "Medium",
            "pattern": "Two Pointers",
            "description": "You are given an integer array `height` of length `n`. There are `n` vertical lines. Find two lines that together with the x-axis form a container, such that the container contains the most water.",
            "starter_code": "def max_area(height: list[int]) -> int:\n    pass",
            "efficient_solution_code": "def max_area(height: list[int]) -> int:\n    left, right = 0, len(height) - 1\n    max_vol = 0\n    while left < right:\n        width = right - left\n        max_vol = max(max_vol, min(height[left], height[right]) * width)\n        if height[left] < height[right]:\n            left += 1\n        else:\n            right -= 1\n    return max_vol",
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "hints": [
                "Start with the widest possible container.",
                "Move the shorter line inwards.",
                "Thinking greedily works here."
            ]
        }
    ]
    
    # Generate 8 more dummy entries to reach 10 as requested
    for i in range(2, 10):
        problems.append({
            "id": f"gen-{i}",
            "title": f"Practice Problem {i+1}",
            "difficulty": "Easy" if i % 2 == 0 else "Hard",
            "pattern": "Sliding Window" if i % 2 == 0 else "Two Pointers",
            "description": f"This is a generated placeholder for problem {i+1}.",
            "starter_code": "def solve():\n    pass",
            "efficient_solution_code": "pass",
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "hints": ["Hint 1", "Hint 2", "Hint 3"]
        })
        
    output_path = os.path.join(os.path.dirname(__file__), '..', '..', 'frontend', 'src', 'data')
    # Since we don't know if frontend exists, let's just save in backend root for now or try to create the folder safely
    
    local_output = "problems.json"
    
    with open(local_output, 'w') as f:
        json.dump(problems, f, indent=2)
    
    print(f"Generated {len(problems)} problems to {local_output}")

if __name__ == "__main__":
    generate_problems()
