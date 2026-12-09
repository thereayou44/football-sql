from football_sql.agent.tools import TOOLS
from football_sql.model import DEFAULT_MODEL, client


def main() -> None:
    messages = [
        {"role": "user", "content": "How many goals did Arsenal score in season 2425?"},
    ]
    tools = [tool.spec() for tool in TOOLS.values()]

    # noinspection PyTypeChecker
    completion = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=messages,
        tools=tools,
    )
    message = completion.choices[0].message

    print("content:", message.content)
    print("tool_calls:", message.tool_calls)


if __name__ == "__main__":
    main()
