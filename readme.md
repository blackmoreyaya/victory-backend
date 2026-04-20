# 🚀 FastAPI + React Starter Kit

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-B73BFE?style=for-the-badge&logo=vite&logoColor=FFD62E)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)

Plantilla base (Boilerplate) lista para producción con autenticación, gestión de roles y un CRUD de usuarios completo. Diseñada para escalar y ser la base de futuros módulos.

## ✨ Características Incluidas

### 🛡️ Backend (FastAPI / Python)
* **Autenticación Segura:** Sistema de login con tokens JWT y expiración.
* **Gestión de Roles:** Perfiles preconfigurados (Root, Admin, Capturista) con protección de rutas.
* **Base de Datos Lista:** Configuración con SQLAlchemy y SQLite (fácilmente escalable a PostgreSQL/MySQL).
* **Bajas Lógicas (Soft Deletes):** Los registros eliminados se desactivan (`is_active = False`) en lugar de borrarse físicamente.
* **Forzar Cambio de Contraseña:** Flujo de `first_time` para usuarios de nuevo ingreso.

### 💻 Frontend (React / Vite)
* **Arquitectura Limpia:** Servicios centralizados (`crudService.js`) con interceptores de Axios.
* **UX/UI Moderna:** Modales interactivos, Tailwind CSS y Lucide Icons.
* **Buscador Optimizado:** Implementación de *Debounce* para búsquedas en tiempo real sin saturar el servidor.
* **Notificaciones Globales:** Integración de `react-hot-toast` para feedback visual (éxitos y errores blindados).
* **Paginación Real:** Control de páginas y límites gestionados desde el backend.

---

## 🛠️ Guía de Instalación (Primeros Pasos)

Sigue estos pasos para levantar el entorno de desarrollo desde cero.

### 1️⃣ Configuración del Backend (Python)

El equivalente a `composer install` o `npm install` en Python se hace activando un entorno virtual y leyendo el archivo `requirements.txt`.

Abre tu terminal en la carpeta del backend y ejecuta:

```bash
# 1. Crear el entorno virtual (la carpeta mágica equivalente a vendor/node_modules)
python -m venv venv

# 2. Activar el entorno virtual
venv\Scripts\activate

# 3. Instalar todas las dependencias
pip install -r requirements.txt

# 4. Correr el back
uvicorn main:app --reload