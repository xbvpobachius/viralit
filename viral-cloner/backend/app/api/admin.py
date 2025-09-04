# en accounts.py (FastAPI)
@router.post("/accounts/create")
def create_account(account: AccountCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.ig_username == account.ig_username).first()
    if existing:
        raise HTTPException(status_code=400, detail="La cuenta ya existe.")
    new_user = User(
        ig_username=account.ig_username,
        ig_password=account.ig_password,
        target_account=account.target_account,
        videos_por_dia=account.videos_por_dia,
        tipo_clonacion=account.tipo_clonacion,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Inicia el scraper en background, NO bloquea la respuesta al frontend
    import threading
    threading.Thread(target=scrape_reels_and_schedule, args=(new_user, db)).start()

    return {"msg": "Cuenta creada"}
