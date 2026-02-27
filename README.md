# CurricuForge 🚀

**CurricuForge** is an AI-powered curriculum generation platform designed to help educators and learners create structured, semester-wise academic curricula. It leverages local Large Language Models (LLMs) to ensure privacy and accessibility.

## ✨ Key Features

- **AI-Powered Generation**: Uses IBM Granite 3.3 2B (via Ollama) to generate comprehensive curricula based on skill, level, and industry focus.
- **Semester-Wise Structure**: Organizes learning into clear milestones with course names, credits, and topics.
- **Export Options**: Export your generated curriculum to high-quality **PDF** or raw **JSON**.
- **Industry Focused**: Incorporates specific industry relevance into every course topic.
- **Local First**: Runs entirely on your local machine using Flask and Ollama.

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Flask-CORS
- **AI Engine**: Ollama (model: `granite3.2:2b`)
- **PDF Generation**: ReportLab
- **Frontend**: Vanilla HTML5, CSS3, JavaScript (ES6+)

## 🚀 Getting Started

### Prerequisites

1.  **Python 3.10+**: Ensure you have Python installed.
2.  **Ollama**: Install [Ollama](https://ollama.com/) on your system.
3.  **Model**: Pull the required model:
    ```bash
    ollama pull granite3.2:2b
    ```

### Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd curricuforge
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the application**:
    ```bash
    python app.py
    ```

4.  **Access the UI**:
    Open your browser and navigate to `http://localhost:5000`.

## 📖 Usage

1.  Enter the **Skill/Topic** (e.g., "Full-Stack Web Development").
2.  Select the **Education Level** and **Number of Semesters**.
3.  Specify **Weekly Hours** and **Industry Focus**.
4.  Click **Generate Curriculum**.
5.  View the structured result on the dashboard and click **Download PDF** to save your curriculum.

## 🏗️ Project Structure

```text
curricuforge/
├── app.py              # Flask server and AI orchestration
├── requirements.txt    # Python dependencies
├── pdf_exports/        # Generated PDF files
├── static/             # Frontend assets (CSS, JS)
└── templates/          # HTML templates
```

## 📝 License

This project is licensed under the MIT License.
