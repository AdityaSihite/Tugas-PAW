from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="API KRS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=3, max_length=15, examples=["IF25-22020"])
    nama: str = Field(..., min_length=3, max_length=100, examples=["Jaringan Komputer"])
    sks: int = Field(..., ge=1, le=6, examples=[3])

    @field_validator("kode")
    @classmethod
    def validasi_kode(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if len(cleaned) < 3:
            raise ValueError("Kode mata kuliah minimal 3 karakter")
        return cleaned

    @field_validator("nama")
    @classmethod
    def validasi_nama(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Nama mata kuliah minimal 3 karakter")
        return cleaned


class MatkulOut(BaseModel):
    kode: str
    nama: str
    sks: int


DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def sapa(nama: str):
    return {"pesan": f"Halo, {nama}! Selamat datang di API KRS."}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = 9):
    hasil = DATA
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:batas]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    kode_cari = kode.strip().upper()
    for matkul in DATA:
        if matkul["kode"] == kode_cari:
            return matkul
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode '{kode_cari}' tidak ditemukan",
    )


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(payload: MatkulIn):
    for matkul in DATA:
        if matkul["kode"] == payload.kode:
            raise HTTPException(
                status_code=409,
                detail=f"Mata kuliah dengan kode '{payload.kode}' sudah ada",
            )
    data_baru = payload.model_dump()
    DATA.append(data_baru)
    return data_baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, payload: MatkulIn):
    kode_cari = kode.strip().upper()
    for idx, matkul in enumerate(DATA):
        if matkul["kode"] == kode_cari:
            if payload.kode != kode_cari and any(
                m["kode"] == payload.kode for m in DATA
            ):
                raise HTTPException(
                    status_code=409,
                    detail=f"Mata kuliah dengan kode '{payload.kode}' sudah ada",
                )
            data_terbaru = payload.model_dump()
            DATA[idx] = data_terbaru
            return data_terbaru
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode '{kode_cari}' tidak ditemukan",
    )


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    kode_cari = kode.strip().upper()
    for idx, matkul in enumerate(DATA):
        if matkul["kode"] == kode_cari:
            DATA.pop(idx)
            return Response(status_code=204)
    raise HTTPException(
        status_code=404,
        detail=f"Mata kuliah dengan kode '{kode_cari}' tidak ditemukan",
    )