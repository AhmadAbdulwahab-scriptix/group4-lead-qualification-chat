"""Gradio 6.x UI wiring for Group 4 conversation history and error handling.

This file provides a minimal chat shell focused on Issue #2 responsibilities:
- Preserving conversation history across consecutive messages
- Validating empty/whitespace input
- Handling model, connection, and timeout errors without crashing
- Offering a Retry button for failed messages and a Clear/Reset button

To integrate the real model later, pass a callable matching
``(message: str, history: list[dict[str, str]]) -> str`` into ``create_app``.
"""

from __future__ import annotations

import gradio as gr

from chat_service import (
    ModelResponder,
    handle_user_message,
    mock_responder,
    reset_conversation,
    retry_last_message,
)


def _format_status(message: str) -> str:
    """Format validation or error feedback cleanly for gr.Markdown."""
    if not message:
        return ""
    return f"**Notice:** {message}"


def create_app(responder: ModelResponder | None = None) -> gr.Blocks:
    """Build and return the Gradio Blocks application."""
    active_responder = responder if responder is not None else mock_responder

    with gr.Blocks(title="Group 4 Lead-Qualification Chat") as demo:
        gr.Markdown(
            "# Lead-Qualification Chat\n"
            "Conversation history and error-handling shell "
            "(temporary mock responder active until Phi-4-mini-instruct is connected)."
        )

        chatbot = gr.Chatbot(
            label="Conversation",
            height=420,
            placeholder="Start a conversation below...",
        )
        status_banner = gr.Markdown(value="", visible=True)
        pending_retry_state = gr.State(value=None)

        user_input = gr.Textbox(
            label="Your message",
            placeholder="Type your message and press Enter...",
            lines=1,
            max_lines=4,
            autofocus=True,
        )

        with gr.Row():
            send_btn = gr.Button("Send", variant="primary")
            retry_btn = gr.Button("Retry last message", variant="secondary")
            clear_btn = gr.Button("Clear conversation", variant="stop")

        def on_send(message: str, history: list[dict] | None):
            updated_history, cleared_input, error_msg, pending = handle_user_message(
                message,
                history,
                active_responder,
            )
            return updated_history, cleared_input, _format_status(error_msg), pending

        def on_retry(pending_message: str | None, history: list[dict] | None):
            updated_history, cleared_input, error_msg, pending = retry_last_message(
                pending_message,
                history,
                active_responder,
            )
            return updated_history, cleared_input, _format_status(error_msg), pending

        def on_clear():
            history, cleared_input, error_msg, pending = reset_conversation()
            return history, cleared_input, _format_status(error_msg), pending

        send_btn.click(
            fn=on_send,
            inputs=[user_input, chatbot],
            outputs=[chatbot, user_input, status_banner, pending_retry_state],
        )
        user_input.submit(
            fn=on_send,
            inputs=[user_input, chatbot],
            outputs=[chatbot, user_input, status_banner, pending_retry_state],
        )
        retry_btn.click(
            fn=on_retry,
            inputs=[pending_retry_state, chatbot],
            outputs=[chatbot, user_input, status_banner, pending_retry_state],
        )
        clear_btn.click(
            fn=on_clear,
            inputs=[],
            outputs=[chatbot, user_input, status_banner, pending_retry_state],
        )

    return demo


if __name__ == "__main__":
    create_app().launch()
