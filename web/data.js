// ===================================================================
//  SEUS DADOS (PT + EN). Edite só este arquivo para personalizar.
//  Textos com { pt, en } aparecem no idioma escolhido no site.
// ===================================================================
window.PORTFOLIO = {
  nome: "Maria Rita",
  cargo: { pt: "Desenvolvedora Fullstack & Modeladora 3D", en: "Fullstack Developer & 3D Artist" },
  avatar: "", // ex: "assets/eu.jpg" (vazio = emoji)
  bio: {
    pt: [
      "Apaixonada por tecnologia e por aprender sempre. Atuo como desenvolvedora Fullstack, com experiência em Frontend, Backend e testes, o que me dá uma visão ampla do desenvolvimento.",
      "Nas horas vagas eu modelo em 3D no Blender. Gosto de desafios e de criar soluções que fazem a diferença.",
    ],
    en: [
      "Passionate about technology and always learning. I work as a Fullstack developer with experience in Frontend, Backend and testing, which gives me a broad view of software development.",
      "In my free time I model in 3D with Blender. I enjoy challenges and building solutions that make a difference.",
    ],
  },
  hobbies: {
    pt: ["📚 Livros e mangás", "🎌 Animes", "🌿 Plantas", "4 gatos: 3 frajolas e 1 siamesa", "☕ Café"],
    en: ["📚 Books and manga", "🎌 Anime", "🌿 Plants", "4 cats: 3 tuxedos and 1 Siamese", "☕ Coffee"],
  },
  habilidades: {
    "Backend": ["C#", ".NET Core", "Java", "Node JS", "APIs", "Microserviços|Microservices", "Service Bus"],
    "Frontend & Mobile": ["React JS", "Angular", "Mobile"],
    "Banco de dados|Databases": ["Oracle", "SQL Server"],
    "Cloud & DevOps": ["Azure", "AWS", "Docker", "Jenkins", "CI/CD", "Git"],
    "Arquitetura & Qualidade|Architecture & Quality": ["Clean Code", "MVC", "MVVM", "MVP", "TDD", "Cypress", "Testes de performance|Performance testing"],
    "Métodos & IA|Methods & AI": ["Scrum", "Kanban", "Claude"],
    "3D": ["Blender", "Three.js"],
  },
  experiencia: [
    {
      periodo: { pt: "Jun 2026 – atual", en: "Jun 2026 – present" },
      cargo: { pt: "Desenvolvedora Fullstack Pleno", en: "Mid-level Fullstack Developer" }, empresa: "Konia Tecnologia",
      descricao: {
        pt: "Promovida a Pleno. Atuo com testes de performance, banco de dados e sistemas legados em VB6 e Delphi, e uso o Claude (IA) no dia a dia para acelerar análise, refatoração e testes.",
        en: "Promoted to mid-level. I work on performance testing, databases and legacy systems in VB6 and Delphi, and use Claude (AI) daily to speed up analysis, refactoring and testing.",
      },
      tags: ["Testes de performance|Performance testing", "SQL", "VB6", "Delphi", "Claude"],
    },
    {
      periodo: { pt: "Out 2024 – Mai 2026", en: "Oct 2024 – May 2026" },
      cargo: { pt: "Desenvolvedora Fullstack Júnior", en: "Junior Fullstack Developer" }, empresa: "Konia Tecnologia",
      descricao: {
        pt: "Time de consultoria, em dois projetos distintos com C#, React, Python e Flutter. Em QA, testes manuais via Azure Test Plans e testes automatizados com Cypress.",
        en: "Consulting team, working on two different projects with C#, React, Python and Flutter. In QA, manual testing with Azure Test Plans and automated tests with Cypress.",
      },
      tags: ["C#", "React", "Python", "Flutter", "Cypress"],
    },
    {
      periodo: { pt: "Abr 2024 – Nov 2024", en: "Apr 2024 – Nov 2024" },
      cargo: { pt: "Desenvolvedora Mobile", en: "Mobile Developer" }, empresa: "Verion Oleohidráulica",
      descricao: {
        pt: "Desenvolvimento mobile com C# e Avalonia, no Backend e no Frontend, usando MVVM, Mediator, TDD, Unit of Work, CQRS e testes unitários.",
        en: "Mobile development with C# and Avalonia on both Backend and Frontend, using MVVM, Mediator, TDD, Unit of Work, CQRS and unit tests.",
      },
      tags: ["C#", "Avalonia", "MVVM", "CQRS", "TDD"],
    },
    {
      periodo: { pt: "Nov 2022 – Ago 2023", en: "Nov 2022 – Aug 2023" },
      cargo: { pt: "Desenvolvedora Backend (Estágio)", en: "Backend Developer (Intern)" }, empresa: "GBM Tech&Controll",
      descricao: {
        pt: "Sistemas em C# e ReactJS com arquiteturas MVC e MVP, injeção de dependência, LINQ e Windows Forms.",
        en: "Systems in C# and ReactJS with MVC and MVP architectures, dependency injection, LINQ and Windows Forms.",
      },
      tags: ["C#", "ReactJS", "MVC", "LINQ"],
    },
    {
      periodo: { pt: "Jan 2022 – Nov 2022", en: "Jan 2022 – Nov 2022" },
      cargo: { pt: "Estagiária de DBA e Suporte", en: "DBA & IT Support Intern" }, empresa: "Rodrimar S/A",
      descricao: {
        pt: "Consultas e inserções em bancos Oracle, suporte ao sistema TOTVS e aos usuários, além de manutenção de servidores, redes e hardware.",
        en: "Queries and inserts in Oracle databases, support for the TOTVS system and end users, plus maintenance of servers, networks and hardware.",
      },
      tags: ["Oracle", "TOTVS", "Suporte|Support", "Redes|Networking"],
    },
  ],
  formacao: [
    { curso: { pt: "Tecnólogo em Análise e Desenvolvimento de Sistemas", en: "Associate Degree, Systems Analysis and Development" }, instituicao: "Universidade Estácio", periodo: "2025 – 2026" },
    { curso: { pt: "Bacharelado em Sistemas de Informação", en: "Bachelor's in Information Systems" }, instituicao: "Universidade Santa Cecília", periodo: "2021 – 2024" },
  ],
  idiomas: { pt: ["Português: nativo", "Inglês: C1", "Espanhol: A2"], en: ["Portuguese: native", "English: C1", "Spanish: A2"] },
  // Modelos 3D feitos no Blender (renders em assets/models, .blend em blender/meus-modelos)
  modelos: [
    { titulo: { pt: "Gatinho Preto", en: "Cute Black Cat" }, imagem: "assets/models/cute_black_cat.png", glb: "assets/models/cute_black_cat.glb",
      descricao: { pt: "Gatinho estilizado com bigodes em curvas e olhos brilhantes. Render em Cycles.", en: "Stylized kitten with curve whiskers and glowing eyes. Rendered in Cycles." }, tags: ["Blender", "Cycles"] },
    { titulo: { pt: "Pinguim", en: "Penguin" }, imagem: "assets/models/pinguuuuu.png", glb: "assets/models/pinguuuuu.glb",
      descricao: { pt: "Pinguim de massinha, modelado a partir de primitivas.", en: "Claymation-style penguin, modeled from primitives." }, tags: ["Blender", "Fan art"] },
    { titulo: { pt: "Este quarto", en: "This room" }, imagem: "assets/models/quarto.jpg", glb: "",
      descricao: { pt: "O quarto isométrico deste site, gerado por script Python no Blender.", en: "The isometric room on this site, generated with a Blender Python script." }, tags: ["Blender", "Python", "Three.js"] },
  ],
  projetos: [
    { titulo: "Coffee Drink", descricao: { pt: "CRUD que calcula a cafeína no organismo de acordo com a quantidade e o tipo de café consumido.", en: "CRUD app that estimates caffeine in your body from the amount and type of coffee you drink." }, tags: ["C#", "Insomnia"], link: "https://github.com/mariarita-dot/Coffee_Drink" },
    { titulo: "Three.js Init", descricao: { pt: "Primeiros experimentos com 3D na web.", en: "First experiments with 3D on the web." }, tags: ["Three.js", "JavaScript"], link: "https://github.com/mariarita-dot/ThreeJSInit" },
    { titulo: "Landing Page JC", descricao: { pt: "Landing page responsiva.", en: "Responsive landing page." }, tags: ["HTML", "CSS"], link: "https://github.com/mariarita-dot/landingPage_JC" },
    { titulo: "Java CRUD", descricao: { pt: "CRUD em Java usando APIs externas como Correios e Google Maps.", en: "Java CRUD using external APIs such as Correios and Google Maps." }, tags: ["Java", "Maven"], link: "https://github.com/mariarita-dot" },
    { titulo: "ToDo List + Docker", descricao: { pt: "Lista de tarefas em Node rodando com Docker.", en: "To-do list in Node running with Docker." }, tags: ["Node", "Docker"], link: "https://github.com/mariarita-dot" },
    { titulo: { pt: "Relógio de Ponto", en: "Time Clock" }, descricao: { pt: "Programa para registrar pontos.", en: "App to log work hours." }, tags: ["C#"], link: "https://github.com/mariarita-dot" },
  ],
  contato: {
    email: "msrita75silva@gmail.com",
    telefone: "(13) 99710-1250",
    github: "https://github.com/mariarita-dot",
    linkedin: "https://www.linkedin.com/in/maria-rita-559048167/",
  },
  curriculo: { pt: "assets/curriculo-maria-rita.pdf", en: "assets/resume-maria-rita-en.pdf" },
};

// idioma compartilhado entre o quarto e a página de portfólio
window.I18N = {
  get lang() {
    try { const l = localStorage.getItem("lang"); if (l === "pt" || l === "en") return l; } catch (e) {}
    return "en"; // padrão: inglês
  },
  set lang(v) { try { localStorage.setItem("lang", v); } catch (e) {} },
  // t({pt,en}) | "pt|en" | "texto"
  t(x) {
    const l = this.lang;
    if (x && typeof x === "object" && !Array.isArray(x)) return x[l] ?? x.pt;
    if (typeof x === "string" && x.includes("|")) return x.split("|")[l === "en" ? 1 : 0];
    return x;
  },
};
