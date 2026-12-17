# 💊 MEDICURE AI – Intelligent Medication Management & Safety Assistant

<p align="center">
  <strong>Smarter Medication Management. Safer Healthcare Decisions.</strong>
</p>

MEDICURE AI is a React-based medication management and safety assistance web application designed to help users organize their medicines, monitor medication schedules, understand potential drug interactions, and explore medicine-related safety information through an intuitive dashboard.

The project aims to make medication management more organized, accessible, and user-friendly through features such as medicine tracking, prescription scanning interface, safety warnings, medication reminders, interaction visualization, and an AI assistant interface.

---

## 📌 Table of Contents

- About the Project
- Key Features
- Application Modules
- Technology Stack
- Project Structure
- Getting Started
- Installation and Setup
- Running the Application
- Screenshots
- Current Project Status
- Future Scope
- Important Disclaimer
- Author

---

## 🎯 About the Project

Managing multiple medicines, remembering dosage schedules, and understanding possible medicine interactions can be challenging.

MEDICURE AI aims to provide a centralized platform where users can organize their medication information and explore potential safety concerns.

The application provides a dashboard-based interface with dedicated modules for managing medicines, reviewing safety warnings, scanning medicine images, tracking reminders, viewing prescription changes, and interacting with an AI assistant interface.

The current version focuses on the frontend prototype and user experience, with scope for future backend and AI integration.

---

## ✨ Key Features

### 1. User Authentication
- Create a new user account.
- Login interface with form validation.
- Basic user information stored using browser Local Storage.

### 2. Interactive Dashboard
- Overview of current medicines.
- Medication statistics.
- Today's reminders.
- Medication safety status.
- Quick navigation to different modules.

### 3. Medicine Management
- View medication information.
- Explore medicine details and active ingredients.
- Preview potential safety implications through a what-if simulation interface.

### 4. Smart Medicine Scanner
- Upload medicine strips, labels, or prescription images.
- Preview uploaded images.
- Explore a simulated OCR-based medicine identification workflow.
- Verify uncertain medicine identification results.

### 5. Medication Safety Warnings
- View potential medication safety concerns.
- Understand detected medicine relationships.
- Explore possible effects and recommended considerations.
- View supporting information displayed in the prototype.

### 6. Medication Reminders
- View scheduled medication timings.
- Track medication status.
- Mark scheduled doses as taken.
- Review timing-related safety information.

### 7. Medication History
- Compare previous and current medication profiles.
- Identify added or removed medicines.
- View dosage changes.
- Review newly identified potential safety flags.

### 8. Drug Interaction Graph
- Explore relationships between different medicines.
- View potential interaction connections.
- Understand medicine-related timing and ingredient considerations.

### 9. AI Assistant Interface
- Interactive chat-style assistant interface.
- Explore medicine-related safety questions.
- View suggested questions and explanations.
- Designed for future integration with a verified medical knowledge base and Retrieval-Augmented Generation (RAG).

### 10. User-Friendly Interface
- Clean and organized dashboard.
- Sidebar-based navigation.
- Light and dark mode support.
- Responsive page layouts.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| JavaScript | Application functionality |
| HTML5 | Web page structure |
| CSS3 | Styling and layouts |
| React Router | Navigation and routing |
| Local Storage | Basic browser-side user data storage |
| Node.js & npm | Development environment and package management |

---

## 📂 Project Structure

```text
MEDICURE/
│
└── medicure/
    │
    ├── public/
    │   ├── index.html
    │   ├── favicon.ico
    │   └── manifest.json
    │
    ├── src/
    │   │
    │   ├── components/
    │   │   ├── Sidebar.js
    │   │   ├── StatCard.js
    │   │   └── WarningCard.js
    │   │
    │   ├── pages/
    │   │   ├── Landing.js
    │   │   ├── Login.js
    │   │   ├── Signup.js
    │   │   ├── Dashboard.js
    │   │   ├── Medicines.js
    │   │   ├── Scanner.js
    │   │   ├── Warnings.js
    │   │   ├── Reminders.js
    │   │   ├── History.js
    │   │   ├── InteractionGraph.js
    │   │   └── AIAssistant.js
    │   │
    │   ├── App.js
    │   ├── App.css
    │   ├── index.js
    │   └── index.css
    │
    ├── package.json
    ├── package-lock.json
    └── .gitignore
```

## 📌 Current Project Status

**Frontend Prototype – Developed**

The current version demonstrates the user interface, navigation, sample medication information, and interactive prototype workflows.

Some modules use predefined sample data or simulated functionality.

The following integrations are planned for future development:

- Real-time medicine identification using OCR.
- AI-powered medicine safety analysis.
- Verified drug interaction database.
- Backend and database integration.
- Advanced AI assistant with RAG.
- Automated medication notifications.

---

## 🔮 Future Scope

MEDICURE AI can be extended with the following capabilities:

1. **AI-Powered Medicine Recognition:** Integrate OCR and image-processing technologies to identify medicines from uploaded prescriptions and medicine labels.

2. **Advanced Drug Interaction Detection:** Connect a verified medication database to identify potential interactions and provide evidence-based information.

3. **AI-Based Healthcare Assistant:** Integrate an LLM with Retrieval-Augmented Generation (RAG) to provide understandable, source-grounded medicine information.

4. **Backend and Database Integration:** Implement secure user authentication, persistent medicine records, and medication history.

5. **Automated Notifications:** Introduce scheduled reminders and notification services.

6. **Personalized Medication Management:** Provide user-specific medication tracking and organized health information.

7. **Accessibility Improvements:** Support multilingual interfaces, readable layouts, and improved accessibility for different categories of users.

---

## ⚠️ Important Disclaimer

MEDICURE AI is an educational software project and frontend prototype.

It is not a certified medical application and does not provide professional medical diagnosis, prescriptions, or treatment recommendations.

The displayed medication information, interaction examples, and simulated results should not be used to make actual healthcare decisions.

Always consult a qualified healthcare professional before starting, stopping, or changing any medication.




