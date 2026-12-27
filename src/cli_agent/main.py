from typing import Optional

from cli_agent.ai.llm import ask_ai
from cli_agent.brain import detect_intent
from cli_agent.config import AppConfig, get_config
from cli_agent.tools.notes import save_note
from cli_agent.tools.whatsapp import (
    send_whatsapp,
    validate_message,
    validate_phone_number,
)
from cli_agent.utils.logging import get_logger, setup_logging

logger = get_logger("cli")


def handle_note(config: AppConfig) -> None:
    """Handle the note creation flow."""
    try:
        text = input("Enter note content: ").strip()
        if not text:
            print("Note content cannot be empty. Note was not saved.")
            return

        result = save_note(text, notes_file=config.notes_file)
        print(f"* {result}")
    except Exception as e:
        logger.error(f"Error saving note: {e}")
        print(f"Error saving note: {e}")


def handle_whatsapp() -> None:
    """Handle WhatsApp message flow with interactive confirmation."""
    try:
        raw_receiver = input(
            "Enter recipient phone number (with country code, e.g. +1234567890): "
        ).strip()
        receiver = validate_phone_number(raw_receiver)

        raw_message = input("Enter message: ").strip()
        message = validate_message(raw_message)

        # Require explicit confirmation before triggering external side-effects
        print("\nWhatsApp Message Details:")
        print(f"  Recipient: {receiver}")
        print(f"  Message:   {message}")
        confirm = (
            input(
                "\nDo you want to proceed and open WhatsApp Web to schedule this "
                "message? (y/N): "
            )
            .strip()
            .lower()
        )

        if confirm not in ("y", "yes"):
            print("Operation cancelled. No message was sent.")
            return

        print("Scheduling message via WhatsApp Web...")
        result = send_whatsapp(receiver, message)
        print(f"* {result}")

    except ValueError as e:
        print(f"Input error: {e}")
    except RuntimeError as e:
        logger.error(f"WhatsApp error: {e}")
        print(f"Error: {e}")
    except Exception as e:
        logger.error(f"Unexpected error in WhatsApp tool: {e}")
        print(f"An unexpected error occurred: {e}")


def handle_ai(user_input: str, config: AppConfig) -> None:
    """Handle AI response flow."""
    try:
        response = ask_ai(user_input, config=config)
        print(f"\n{response}\n")
    except ValueError as e:
        print(f"\nConfiguration error: {e}\n")
    except RuntimeError as e:
        print(f"\nAI Error: {e}\n")
    except Exception as e:
        logger.error(f"Unexpected AI error: {e}")
        print(f"\nAn unexpected error occurred while contacting AI: {e}\n")


def run_cli(config: Optional[AppConfig] = None) -> None:
    """Main CLI execution loop."""
    cfg = config if config is not None else get_config()
    setup_logging(cfg.log_level)

    print("========================================")
    print("        Welcome to CLI-AGENT            ")
    print("========================================")
    print("Commands:")
    print("  - Type 'note' to create a timestamped note")
    print("  - Type 'whatsapp' to send a message via WhatsApp Web")
    print("  - Type 'exit', 'quit', or 'bye' to exit")
    print("  - Or ask any question to chat with AI!")
    print("----------------------------------------\n")

    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue

            intent = detect_intent(user_input)

            if intent == "exit":
                print("Goodbye!")
                break

            if intent == "note":
                handle_note(cfg)
            elif intent == "whatsapp":
                handle_whatsapp()
            elif intent == "ai":
                handle_ai(user_input, cfg)
            else:
                print("Sorry, I didn't understand your request.")

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
        except Exception as e:
            logger.error(f"Unhandled error in main loop: {e}")
            print(f"An unexpected error occurred: {e}")


def main() -> None:
    """Entry point for console script."""
    run_cli()


if __name__ == "__main__":
    main()
