"""Prompts used by tutorial lesson 04 (arguments & message rendering)."""

from mcp.server.mcpserver import AssistantMessage, MCPServer, Message, UserMessage


def register(server: MCPServer) -> None:
    @server.prompt()
    def greeting(name: str) -> str:
        """A simple single-message prompt."""
        return f"Say hello to {name} and introduce yourself briefly."

    @server.prompt()
    def summarize_document(document: str, focus: str = "key points") -> list[Message]:
        """Ask the model to summarize a document with a given focus."""
        return [
            UserMessage(
                f"Summarize the following document, focusing on {focus}.\n\n{document}"
            )
        ]

    @server.prompt()
    def code_review(code: str, language: str = "python") -> list[Message]:
        """Prompt with two arguments."""
        return [
            UserMessage(
                f"Review this {language} code for bugs and style issues:\n\n{code}"
            )
        ]

    @server.prompt()
    def brainstorm(topic: str) -> list[Message]:
        """A multi-message conversation — the Inspector renders every message."""
        return [
            UserMessage(f"I need ideas for {topic}."),
            AssistantMessage("Sure — do you want practical ideas or wild ones?"),
            UserMessage("Give me three of each, ranked by effort."),
        ]
