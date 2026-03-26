/**
 * chatbot.js - AI Chat Assistant
 */

document.addEventListener('DOMContentLoaded', function () {

    var chatForm = document.getElementById('chatForm');
    var chatInput = document.getElementById('chatInput');
    var chatMessages = document.getElementById('chatMessages');
    var typingIndicator = document.getElementById('typingIndicator');
    var sendBtn = document.getElementById('sendBtn');
    var clearBtn = document.getElementById('clearChatBtn');

    if (!chatForm) {
        console.log('ERROR: Chat form not found on page');
        return;
    }

    console.log('Chatbot JS loaded successfully');

    // Scroll to bottom on page load
    scrollToBottom();

    // ===== SEND MESSAGE =====
    chatForm.addEventListener('submit', function (e) {
        e.preventDefault();

        var message = chatInput.value.trim();
        if (!message) return;

        console.log('Sending: ' + message);

        // 1. Show user message on screen
        addUserMessage(message);

        // 2. Clear input
        chatInput.value = '';
        sendBtn.disabled = true;

        // 3. Show typing dots
        typingIndicator.style.display = 'flex';
        scrollToBottom();

        // 4. Send to Flask backend
        fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message
            })
        })
        .then(function (response) {
            console.log('Response status: ' + response.status);
            return response.json();
        })
        .then(function (data) {
            console.log('Got AI response');

            // Hide typing dots
            typingIndicator.style.display = 'none';

            // Show AI response
            if (data && data.response) {
                addAIMessage(data.response, data.timestamp || '');
            } else {
                addAIMessage('Sorry, I could not process that. Please try again.', '');
            }

            scrollToBottom();
        })
        .catch(function (error) {
            console.log('Fetch error: ' + error);

            // Hide typing dots
            typingIndicator.style.display = 'none';

            // Show error
            addAIMessage('Sorry, something went wrong. Please check your connection and try again.', '');
            scrollToBottom();
        })
        .finally(function () {
            sendBtn.disabled = false;
            chatInput.focus();
        });
    });

    // ===== SUGGESTION BUTTONS =====
    var sugBtns = document.querySelectorAll('.suggestion-btn');
    for (var i = 0; i < sugBtns.length; i++) {
        sugBtns[i].addEventListener('click', function () {
            var msg = this.getAttribute('data-msg');
            chatInput.value = msg;
            chatForm.dispatchEvent(new Event('submit'));
        });
    }

    // ===== CLEAR CHAT =====
    if (clearBtn) {
        clearBtn.addEventListener('click', function () {
            if (!confirm('Clear all chat history?')) return;

            fetch('/api/chat/clear', { method: 'POST' })
            .then(function (res) { return res.json(); })
            .then(function () {
                // Remove all messages except the welcome
                var allBubbles = chatMessages.children;
                while (allBubbles.length > 1) {
                    chatMessages.removeChild(allBubbles[allBubbles.length - 1]);
                }
            })
            .catch(function (err) {
                console.log('Clear error: ' + err);
            });
        });
    }

    // ===== ADD USER MESSAGE TO CHAT =====
    function addUserMessage(text) {
        var initial = (typeof USER_INITIAL !== 'undefined') ? USER_INITIAL : 'U';
        var time = getCurrentTime();

        var div = document.createElement('div');
        div.style.cssText = 'display:flex; gap:10px; max-width:85%; align-self:flex-end; animation: fadeInUp 0.3s ease;';

        div.innerHTML =
            '<div style="padding:14px 18px; background:#2563eb; color:white; border-radius:12px; border-top-right-radius:4px; font-size:0.9rem; line-height:1.6;">' +
                '<p style="margin:0;">' + escapeHtml(text) + '</p>' +
                '<span style="display:block; font-size:0.7rem; margin-top:6px; opacity:0.7;">' + time + '</span>' +
            '</div>' +
            '<div style="width:36px; height:36px; background:#334155; color:white; border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0; font-size:0.85rem; font-weight:700;">' +
                initial +
            '</div>';

        chatMessages.appendChild(div);
        scrollToBottom();
    }

    // ===== ADD AI MESSAGE TO CHAT =====
    function addAIMessage(text, timestamp) {
        var time = timestamp || getCurrentTime();

        // Format text: bold markers, newlines, bullets
        var formatted = text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\n/g, '<br>')
            .replace(/• /g, '&bull; ')
            .replace(/- /g, '&bull; ');

        var div = document.createElement('div');
        div.style.cssText = 'display:flex; gap:10px; max-width:85%; align-self:flex-start; animation: fadeInUp 0.3s ease;';

        div.innerHTML =
            '<div style="width:36px; height:36px; background:#eff6ff; color:#2563eb; border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0; font-size:0.9rem;">' +
                '<i class="fas fa-robot"></i>' +
            '</div>' +
            '<div style="padding:14px 18px; background:#f1f5f9; border-radius:12px; border-top-left-radius:4px; font-size:0.9rem; line-height:1.7; color:#334155;">' +
                '<p style="margin:0;">' + formatted + '</p>' +
                '<span style="display:block; font-size:0.7rem; margin-top:6px; opacity:0.5;">' + time + '</span>' +
            '</div>';

        chatMessages.appendChild(div);
        scrollToBottom();
    }

    // ===== SCROLL TO BOTTOM =====
    function scrollToBottom() {
        setTimeout(function () {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }, 100);
    }

    // ===== GET CURRENT TIME =====
    function getCurrentTime() {
        var now = new Date();
        var hours = now.getHours();
        var mins = now.getMinutes();
        var ampm = hours >= 12 ? 'PM' : 'AM';
        hours = hours % 12;
        hours = hours ? hours : 12;
        mins = mins < 10 ? '0' + mins : mins;
        return hours + ':' + mins + ' ' + ampm;
    }

    // ===== ESCAPE HTML =====
    function escapeHtml(text) {
        var div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});

// CSS Animation
var styleSheet = document.createElement('style');
styleSheet.textContent = '@keyframes fadeInUp { from { opacity:0; transform:translateY(10px); } to { opacity:1; transform:translateY(0); } }';
document.head.appendChild(styleSheet);