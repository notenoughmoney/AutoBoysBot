using HtmlAgilityPack;

namespace bot {
    class Parser {
        const string url = "https://baneks.ru/";
        const string exceptionAnecdote = "Соре, мужик. Произошла ошибка при получении анека из интернета.\n" +
            "Но всё равно держи базу:\n" +
            "Купил мужик шляпу, а она ему как раз.";

        static Random rnd = new Random();
        static HtmlWeb web = new HtmlWeb();
        const string XPathExpression = "/html/body/main/section/article/p";

        static public string getAnecdote() {
            int anecdoteNumber = rnd.Next(1, 1143);
            try {
                HtmlDocument doc = web.Load(url + Convert.ToString(anecdoteNumber));
                return doc.DocumentNode.SelectSingleNode(XPathExpression).InnerText;
            } catch {
                return exceptionAnecdote;
            }
        }
    }
}
