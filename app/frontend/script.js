
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");
// Get or create a conversation ID
const conversationId =
    localStorage.getItem("conversationId") || "CONV001";

localStorage.setItem("conversationId", conversationId);
// Display a message in the chat window
function addMessage(message, className) {
    const messageDiv = document.createElement("div");

    messageDiv.classList.add("message", className);
    messageDiv.textContent = message;

    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageDiv;
}

// Load previous chat messages from the database
async function loadChatHistory() {

    try {

        const response = await fetch(
            `http://127.0.0.1:8000/history/${conversationId}`
        );

        if (!response.ok) {
            throw new Error("Unable to load chat history.");
        }

        const data = await response.json();

        // Display previous messages
        data.messages.forEach((message) => {

            const className =
                message.role === "user"
                    ? "user-message"
                    : "bot-message";

            addMessage(message.message, className);

        });

    } catch (error) {

        console.error("Chat history error:", error);

    }
}
// Load chat history when the page opens
loadChatHistory();
// Handle customer message submission
chatForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const question = userInput.value.trim();

    if (!question) {
        return;
    }

    // Display customer's message
    addMessage(question, "user-message");

    userInput.value = "";

    sendButton.disabled = true;

    // Display loading message
    const loadingMessage = addMessage(
        "SupportPilot AI is thinking...",
        "bot-message"
    );

    try {

        // Send question to FastAPI
        const response = await fetch(
            "http://127.0.0.1:8000/chat",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    question: question,
                    conversation_id: conversationId
                })
            }
        );

        if (!response.ok) {
            throw new Error("Unable to get a response from the server.");
        }

        const data = await response.json();

        // Replace loading message with AI response
        loadingMessage.textContent = data.answer;

    } catch (error) {

        loadingMessage.textContent =
            "Sorry, something went wrong. Please try again.";

        console.error("Error:", error);

    } finally {

        sendButton.disabled = false;
        userInput.focus();

    }

});
