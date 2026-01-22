### --- START & MAIN MENU ---
start-hello = Hello! Please choose your language.
lang-selected = ✅ Great! English is selected. Now you can use the menu buttons below to manage your greetings 👇

# Main Menu Buttons
check = 🟰 Check
delete = ➖ Delete
create = ➕ Create
btn-back = ⬅️ Back
btn-cancel = ❌ Cancel
cancelled = ❌ Action cancelled.
err-use-buttons = ⚠️ Please use the menu buttons, not the text.

### --- STEP 1: CHAT SELECTION ---
step-1-choose = Step 1. Choose a chat from the list below:
btn-choose-group = 📂 Select Group
default-group-name = Selected Group
no-chats-found = ⚠️ I couldn't find any chats. Add me to a group first!
err-bot-not-in-chat = ❌ I am not a member of this group. Please add me there or choose another one.
err-bot-no-access = ❌ I cannot access this chat. Please ensure I am added to the group.

### --- STEP 2: USER SELECTION ---
step-2-choose-user = Step 2. Choose a person from the list below:
btn-choose-user = 👤 Select User
placeholder-select-user = Select a user or type a name...
no-users-found = ⚠️ I don't see any users yet.
err-user-selection = Error selecting user.

### --- STEP 3-5: CONGRATULATION DETAILS ---
step-3-reason = Step 3. What is the occasion? (e.g., Birthday, Promotion)

step-4-style = Step 4. Choose the congratulation style:
step-4-custom-prompt = ✍️ Please write the style you want for the greeting:
btn-funny = 😎 Funny
btn-formal = 👔 Formal
btn-heartfelt = 🤗 Heartfelt
btn-custom = ✨ Custom

step-5-template = Step 5. Choose the card template:
btn-balloons = 🎈 Balloons
btn-cake = 🎂 Cake
btn-space = 🚀 Space
btn-neutral = 12 Neutral

### --- STEP 6: PHOTO ---
step-6-photo = Step 6. Send a photo of the person (as an image) 📸 Or type 'no' to skip.
feedback-photo-saved = ✅ Photo saved.
feedback-photo-skipped = 👌 Photo skipped.
err-photo = ⚠️ I expect either a photo or the text 'no'.

### --- STEP 7-8: DATE & TIME ---
step-7-date = Step 7. Choose a date from the calendar:
err-date-past = ⛔️ You cannot select a date in the past! Try again.
err-date-future = ⛔️ Planning is limited to 1 year ahead.

step-8-time = ✅ Date selected. Now select the time:
btn-choose-time =  Select Time

### --- STEP 9: SPECIFIC WISHES ---
step-9-description = ✍️ Do you have any specific wishes for the AI? Write them below or send «-» to skip.
feedback-desc-skipped = 👌 No specific wishes added.
feedback-desc-saved = 📝 Wishes saved.
err-text-only = ⚠️ Please send a text message or «-» to skip.

### --- SUMMARY & CONFIRMATION ---
summary-caption = ✅ Check the details:
summary-chat = 💬 Chat
summary-user = 👤 User
summary-reason = 🎉 Reason
summary-style = 🎨 Style
summary-template = 🖼 Template
summary-photo = 📸 Photo
summary-date = 📅 Date
summary-time = ⏰ Time
summary-wishes = 📝 Wishes
summary-confirm = Is everything correct?

btn-confirm = ✅ Yes, queue it
final_ok = ✅ Great! The congratulation is queued.
final_not_ok = ❌ Cancelled. Type /create to start over.

### --- AI GENERATION ---
wait-ai-generating = ⏳ AI is generating the congratulation... This will take a few seconds.
wait-ai-regenerating = 🔄 Rewriting...

ai-result-header = ✨ Here is the result: What should we do next?

    { $text }
ai-new-result = ✨ New draft:

    { $text }

btn-approve = ✅ Approve & Send
btn-regenerate = 🔄 Regenerate
confirm-back-label = You went back. Is everything correct?

### --- TASK MANAGEMENT ---
no_planned = You have no scheduled greetings.
list_header = Your scheduled greetings:
date_label = Date
reason_label = Reason
task_id = Task ID:

no_active_del = You have no active tasks to delete 🤷‍♂️
click_del = Click on a task to delete it:
deleted_ok = ✅ Task deleted!
del_error = Error while deleting.

### --- NOTIFICATIONS ---
notify-bot-kicked = ⚠️ The bot was removed from the group "{ $chat_title }".
    All pending tasks have been moved to the archive.
    ⏳ Important: If the bot is not returned to the group within 10 days, these tasks will be permanently deleted.
success-created = ✅ Greeting successfully created and added to the queue!
archive_header = ⚠️ Archived (Bot removed):
archive_note = (Will be deleted in 10 days)

notify-tasks-restored = ✅ Bot returned to group "{ $chat_title }"!
    ♻️ Your tasks ({ $count }) have been successfully restored from the archive.

bot-welcome-group = Hello everyone! I'm back and ready to work. 🫡