"""Human-in-the-loop tools provided by Google ADK.

All tools are exposed via get_human_input_tools() so every tool file
follows the same function-based pattern.
"""

from google.adk.tools import get_user_choice, request_input


def get_human_input_tools() -> list:
    """Return ADK's built-in human-input tools.

    Tools returned:
        request_input    – ask the user an open-ended question and wait for text
        get_user_choice  – present the user with a set of options to choose from
    """
    return [request_input, get_user_choice]
