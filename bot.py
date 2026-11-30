
from neonize.client import NewClient
from neonize.events import ConnectedEv, MessageEv
from neonize import extract_text

from agent import chat_with_agent



client = NewClient("whatsapp_session.db")


conversation_histories = {}


@client.event(ConnectedEv)
def on_connected(client, event):
    print("NOVA connected successfully!", flush=True)


@client.event(MessageEv)
def on_message(client, event):

  
    message_text = extract_text(event.Message).strip()

   
    if not message_text:
        return

  
    if event.Info.MessageSource.IsFromMe:
        return

  
    chat = event.Info.MessageSource.Chat
    sender = event.Info.MessageSource.Sender

    
    customer_id = str(sender.User)

    print(
        f"Received from {customer_id}: {message_text}",
        flush=True
    )

    try:
      
        history = conversation_histories.get(customer_id, [])

      
        print("Sending message to Gemini...", flush=True)

        response, updated_history = chat_with_agent(
            message_text,
            history
        )

        print("Gemini responded!", flush=True)

        
        conversation_histories[customer_id] = updated_history

      
        print("NOVA response:", response, flush=True)

       
        send_result = client.send_message(chat, response)

        print(
            "Message sent! ID:",
            send_result.ID,
            flush=True
        )

    except Exception as e:
        print("BOT ERROR:", repr(e), flush=True)


if __name__ == "__main__":

    print("Starting NOVA...", flush=True)

    client.connect()
