import os
import uuid
import shutil
import subprocess
from pathlib import Path

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException
)

from fastapi.middleware.cors import CORSMiddleware

from fastapi.responses import FileResponse


BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


app = FastAPI(
    title="Song Edit with Ritesh AI"
)


app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)


ALLOWED = {
    ".mp3",
    ".wav",
    ".flac",
    ".m4a",
    ".ogg",
    ".aac"
}


@app.get("/")
def root():

    return {
        "status": "online",
        "service": "Song Edit with Ritesh"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.post("/api/remove-vocals")
async def remove_vocals(
    file: UploadFile = File(...)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="No file selected."
        )


    extension =
        Path(file.filename).suffix.lower()


    if extension not in ALLOWED:

        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
        )


    job_id =
        uuid.uuid4().hex


    input_file =
        UPLOAD_DIR / (
            job_id + extension
        )


    try:

        with open(
            input_file,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )


        command = [

            "python",

            "-m",
            "demucs",

            "--two-stems=vocals",

            "--mp3",

            "--mp3-bitrate",
            "320",

            "-o",
            str(OUTPUT_DIR),

            str(input_file)
        ]


        process =
            subprocess.run(
                command,

                stdout=subprocess.PIPE,

                stderr=subprocess.PIPE,

                text=True
            )


        if process.returncode != 0:

            print(process.stdout)
            print(process.stderr)

            raise HTTPException(
                status_code=500,
                detail="AI processing failed."
            )


        track =
            input_file.stem


        instrumental = None


        for model in [
            "htdemucs",
            "htdemucs_ft",
            "mdx",
            "mdx_extra"
        ]:

            path =
                OUTPUT_DIR / model / track / "no_vocals.mp3"


            if path.exists():

                instrumental = path

                break


        if instrumental is None:

            matches =
                list(
                    OUTPUT_DIR.rglob(
                        "no_vocals.mp3"
                    )
                )


            for match in matches:

                if track in str(match):

                    instrumental = match

                    break


        if instrumental is None:

            raise HTTPException(
                status_code=500,
                detail=
                "Instrumental file not generated."
            )


        filename =
            Path(
                file.filename
            ).stem + "_instrumental.mp3"


        relative =
            instrumental.relative_to(
                OUTPUT_DIR
            )


        return {

            "success": True,

            "filename": filename,

            "download_url":
                "/api/download/"
                + str(relative).replace(
                    "\\",
                    "/"
                )

        }


    finally:

        if input_file.exists():

            input_file.unlink()


@app.get(
    "/api/download/{file_path:path}"
)
def download(file_path: str):

    base =
        OUTPUT_DIR.resolve()


    requested =
        (OUTPUT_DIR / file_path).resolve()


    if not str(requested).startswith(
        str(base)
    ):

        raise HTTPException(
            status_code=403,
            detail="Invalid path."
        )


    if not requested.exists():

        raise HTTPException(
            status_code=404,
            detail="File not found."
        )


    return FileResponse(

        requested,

        media_type="audio/mpeg",

        filename=requested.name
      )
