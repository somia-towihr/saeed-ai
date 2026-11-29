
const button = document.getElementById("generateBtn");
const lesson = document.getElementById("lesson");
const lessonContent = document.getElementById("lessonContent");
const quiz = document.getElementById("quiz");
const quizContent = document.getElementById("quizContent");

const lessons = {
  photosynthesis: {
    en: {
      title: "Photosynthesis",
      explanation: "Plants use sunlight, water, and carbon dioxide to make glucose. Oxygen is released during this process.",
      question: "What energy source do plants use?",
      options: ["Sunlight", "Sound", "Wind"],
      answer: 0
    },
    ar: {
      title: "البناء الضوئي",
      explanation: "تستخدم النباتات ضوء الشمس والماء وثاني أكسيد الكربون لصنع الجلوكوز، وينطلق الأكسجين خلال هذه العملية.",
      question: "ما مصدر الطاقة الذي تستخدمه النباتات؟",
      options: ["ضوء الشمس", "الصوت", "الرياح"],
      answer: 0
    }
  }
};

button.addEventListener("click", () => {
  const age = Number(document.getElementById("age").value);
  const level = document.getElementById("level").value;
  const topic = document.getElementById("topic").value.trim().toLowerCase();
  const language = document.getElementById("language").value;

  lesson.hidden = false;
  quiz.hidden = true;
  lessonContent.replaceChildren();
  quizContent.replaceChildren();

  if (!age || age < 5 || age > 100 || !level || !topic) {
    lessonContent.textContent =
      "Please enter a valid age, educational level, and topic.";
    return;
  }

  const data = lessons[topic]?.[language];

  if (!data) {
    lessonContent.textContent =
      language === "ar"
        ? "النسخة التجريبية تدعم حاليًا موضوع Photosynthesis فقط."
        : "This demo currently supports Photosynthesis only.";
    return;
  }

  const heading = document.createElement("h3");
  heading.textContent = data.title;

  const paragraph = document.createElement("p");
  paragraph.textContent = data.explanation;

  const note = document.createElement("p");
  note.textContent =
    language === "ar"
      ? `العمر: ${age} | المستوى: ${level}`
      : `Age: ${age} | Level: ${level}`;

  lessonContent.append(heading, paragraph, note);

  quiz.hidden = false;

  const question = document.createElement("p");
  question.textContent = data.question;
  quizContent.appendChild(question);

  data.options.forEach((option, index) => {
    const optionButton = document.createElement("button");
    optionButton.textContent = option;

    optionButton.addEventListener("click", () => {
      const feedback = document.createElement("p");
      feedback.textContent =
        index === data.answer
          ? (language === "ar" ? "إجابة صحيحة! 🎉" : "Correct! 🎉")
          : (language === "ar" ? "حاول مرة أخرى." : "Try again.");

      quizContent.appendChild(feedback);

      quizContent.querySelectorAll("button").forEach(btn => {
        btn.disabled = true;
      });
    });

    quizContent.appendChild(optionButton);
  });
});
