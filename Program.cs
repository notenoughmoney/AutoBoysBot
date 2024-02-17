using bot;
using System.Net;
using Telegram.Bot;
using Telegram.Bot.Exceptions;
using Telegram.Bot.Polling;
using Telegram.Bot.Types;
using Telegram.Bot.Types.Enums;

var botClient = new TelegramBotClient("6656702122:AAE2B_t3GsXT2y4wcTfFd9L9I4kVOuVD7ZA");

using CancellationTokenSource cts = new();

ReceiverOptions receiverOptions = new() {
    AllowedUpdates = Array.Empty<UpdateType>()
};

botClient.StartReceiving(
    updateHandler: HandleUpdateAsync,
    pollingErrorHandler: HandlePollingErrorAsync,
    receiverOptions: receiverOptions,
    cancellationToken: cts.Token
);

Dictionary<string, DateTime> birthdays = new Dictionary<string, DateTime> { 
    { "Егора",          new DateTime(2002, 1, 13) },
    { "Димы Васильева", new DateTime(2001, 3, 19) },
    { "Гриши",          new DateTime(2001, 4, 20) },
    { "Жени",           new DateTime(2001, 5, 20) },
    { "Серёги",         new DateTime(2001, 6, 26) },
    { "Вовы",           new DateTime(2001, 8, 27) },
    { "Димы Кряжева",   new DateTime(2001, 9, 21) }
};

while (true) {

    DateTime currentTime = TimeZoneInfo.ConvertTime(DateTime.Now, TimeZoneInfo.FindSystemTimeZoneById("Asia/Irkutsk"));

    if (currentTime.Hour == 8) {
        var birthdayPeople = birthdays.Where(kv => kv.Value.Month == currentTime.Month && kv.Value.Day == currentTime.Day);
        if (birthdayPeople.Any()) {
            string message = "Друзья, сегодня день рождения у\n";

            foreach (var person in birthdayPeople) {
                message += $"✨{person.Key}✨\n";
            }

            message += "\nПоздравляем его 🎉🎉🎉,\n";
            message += "а также желаем счастья и здоровья 🤩";

            long groupChatId = -1001984590263; // актуальный ID автоботовской группы
            try {
                botClient.SendTextMessageAsync(groupChatId, message);
            } catch (Exception ex) {
                Console.WriteLine($"Произошла ошибка: {ex.Message}");
            }
        }
    }

    await Task.Delay(1000 * 60 * 60);
}


async Task HandleUpdateAsync(ITelegramBotClient botClient, Update update, CancellationToken cancellationToken) {
    if (update.Message is not { } message)
        return;
    if (message.Text is not { } messageText)
        return;

    var chatId = update.Message.Chat.Id;

    Console.WriteLine($"Received a '{update.Message.Text}' message");

    string[] arrayStatus = { "Бот", "бот" };
    string[] arrayAnecdote = { "Анек", "анек", "Анекдот", "анекдот" };

    if (arrayStatus.Contains(update.Message.Text)) {
        Message sentMessage = await botClient.SendTextMessageAsync(
            chatId: chatId,
            text: "Я жив",
            cancellationToken: cancellationToken);
    } else if (arrayAnecdote.Contains(update.Message.Text)) {
        Message sentMessage = await botClient.SendTextMessageAsync(
            chatId: chatId,
            text: Parser.getAnecdote(),
            cancellationToken: cancellationToken);
    }
}

Task HandlePollingErrorAsync(ITelegramBotClient botClient, Exception exception, CancellationToken cancellationToken) {
    var ErrorMessage = exception switch {
        ApiRequestException apiRequestException
            => $"Telegram API Error:\n[{apiRequestException.ErrorCode}]\n{apiRequestException.Message}",
        _ => exception.ToString()
    };

    Console.WriteLine(ErrorMessage);
    return Task.CompletedTask;
}