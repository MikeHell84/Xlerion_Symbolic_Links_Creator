Xlerion Symbolic Links Creator (XlerionSLC)
XlerionSLC es una aplicación de escritorio para Windows, desarrollada en Python con la librería CustomTkinter. Permite a los usuarios crear, gestionar y verificar enlaces simbólicos de una manera gráfica e intuitiva. Esta herramienta es ideal para optimizar flujos de trabajo, como redirigir carpetas de proyectos pesados desde un disco duro externo a un SSD para mejorar la velocidad de acceso, sin tener que mover los archivos originales.

<!-- Reemplaza esta URL con una captura de pantalla de tu app -->

Características Principales
Interfaz Gráfica Intuitiva: Olvídate de la consola. Crea y gestiona enlaces con unos pocos clics.

Creación y Edición Sencilla: Un formulario claro para definir la ruta de origen, la ruta del enlace y una descripción.

Verificación de Estado: La aplicación comprueba automáticamente si los enlaces están "OK" (activos) o "Rotos" (si el origen o el destino se ha movido).

Gestión de Sesiones: Guarda y carga automáticamente la última base de datos de enlaces utilizada para continuar tu trabajo donde lo dejaste.

Soporte para Múltiples Bases de Datos: Permite cargar diferentes archivos .json con listas de enlaces, ideal para gestionar distintos proyectos.

Elevación de Privilegios Automática: La aplicación solicita automáticamente los permisos de Administrador necesarios en Windows para funcionar correctamente.

Instalación y Uso
Para ejecutar el programa desde el código fuente, sigue estos pasos:

1. Prerrequisitos
Asegúrate de tener instalado Python 3 en tu sistema. Luego, instala la librería necesaria:

pip install customtkinter

2. Estructura de Archivos
Coloca los archivos del proyecto en la siguiente estructura para que todo funcione correctamente:

Xlerion_Symbolic_Links_Creator/
├── icon.ico              # El ícono de la aplicación
└── XlerionSLC.py         # El script principal de Python

3. Ejecutar el Programa
Abre una terminal en la carpeta del proyecto y ejecuta:

python XlerionSLC.py

Compilación a .EXE
Para compilar la aplicación en un único archivo ejecutable para Windows, necesitarás PyInstaller.

Instalar PyInstaller:

pip install pyinstaller

Ejecutar el Comando de Compilación:
Abre una terminal en la carpeta del proyecto y usa el siguiente comando. Este comando empaqueta todo en un solo archivo, oculta la consola de fondo e incrusta el ícono.

pyinstaller --onefile --windowed --icon="icon.ico" XlerionSLC.py

Encontrar el .EXE:
Una vez finalizado el proceso, encontrarás el archivo XlerionSLC.exe dentro de una nueva carpeta llamada dist.

Cómo Subir este Proyecto a GitHub
Sigue estos comandos paso a paso desde una terminal de Git abierta en la carpeta de tu proyecto.

1. Inicializar el Repositorio
Si aún no lo has hecho, inicializa un repositorio de Git en tu carpeta.

git init

2. Añadir los Archivos
Agrega todos los archivos del proyecto al área de preparación (staging).

git add .

3. Crear el Primer Commit
Guarda los cambios con un mensaje descriptivo.

git commit -m "Versión inicial de XlerionSLC"

4. Cambiar el Nombre de la Rama a main (Buena práctica)
git branch -M main

5. Conectar tu Repositorio Local con GitHub
Usa la URL de tu repositorio que creaste en GitHub.

git remote add origin [https://github.com/MikeHell84/Xlerion_Symbolic_Links_Creator.git](https://github.com/MikeHell84/Xlerion_Symbolic_Links_Creator.git)

6. Subir los Archivos a GitHub
Empuja tus archivos a la rama main de tu repositorio remoto.

git push -u origin main

¡Y listo! Tu proyecto ahora estará visible en tu perfil de GitHub.

📄 Créditos
Creado por: Miguel Rodriguez Martinez (xlerion.com)

Asistido por IA: Gemini (Google)