; msx/st3.asm (included by msx/far10.asm; F7f): RoboCop's state 3, map 4's claws holding him (msx/boss4.asm
; c_catch asks it; F8b5: map 3's clamps, msx/far17.asm x_o13); its bytes ST3 (msx/ram.inc) at MAPRAM + 0E0h.

; --- RoboCop's state 3 (player_st3 $17DF4, $17F56, $17FA8; msx/robocop.asm st_three through FAR10's j_st3_10): held
; by the claws, his attack's presses counted in windows of 32 ticks (8 a window on Hard: $17FA0); three windows won
; free him (state 0, the claws let go); a window lost: one won taken back, or with none won 4 energy (x DAMAGE_X),
; his life at the last. He stays at the arm's x. His frames (F7h1): s3_frame.
x_st3_10:
        ld a,(r_f237)
        bit 7,a
        jr nz,s3a
        or 080h
        ld (r_f237),a
        xor a
        ld (ST3_W),a
        ld (ST3_T),a
        ld (ST3_P),a
        ld a,DIFF               ; (by the Difficulty: 4 Easy, 6 Normal, 8 Hard, 10 Hardest)
        ld hl,st3_need
        add a,l
        ld l,a
        jr nc,s3n
        inc h
s3n:
        ld a,(hl)
        ld (ST3_N),a
s3a:
        if SPD_S3B
        call s3_frame
        endif
        ld a,(joy_new)
        bit 4,a
        jr z,s3b
        ld hl,ST3_P
        inc (hl)
s3b:
        ld hl,ST3_T
        ld a,(hl)
        inc a
        cp 32
        jr nc,s3w
        ld (hl),a
        ret
s3w:
        xor a
        ld (hl),a
        ld hl,ST3_P
        ld a,(hl)
        ld (hl),0
        ld hl,ST3_N
        cp (hl)
        jr nc,s3won
        ld hl,ST3_W             ; lost: a window won taken back
        ld a,(hl)
        or a
        jr z,s3loss
        dec (hl)
        ret
s3loss:                         ; (his loss as a touch's, robo_loss: none in a cheat build with INVULN; his flash)
        ld a,4*DAMAGE_X
        call robo_loss
        if V9K                  ; (jy9) the arcade's flash is one tick long here ($FFB25C 2, his two parts): the count's last green one
        ld a,(r_hurt)           ; (msx/v9k/v9r4.asm m4r_g)
        cp 8
        jr nz,s3ls1
        ld a,5
        ld (r_hurt),a
s3ls1:
        endif
        ld a,(r_energy)
        or a
        ret nz
s3die:                          ; (4 or less left: his life)
        ld a,0FFh
        ld (ST3_W),a
        ld a,6
        jr s3go
s3won:
        ld hl,ST3_W
        inc (hl)
        ld a,(hl)
        cp 3
        ret c
        ld a,1
        ld (ST3_E),a
        xor a
s3go:
        ld (r_next),a
        ld hl,r_f236
        set 6,(hl)
        ret
        if SPD_S3B
s3_frame:                       ; (F7h1) his frames (player_frames_st3 $1911A, REA): legs $1C ($1D crouched: $FFB244
        ld b,2                  ; 4, kept from his catch, player_st3 not calling player_aim) and the torso $19 + the
        ld a,(r_dir)            ; windows won, never mirrored, lowered by player_bob ($19060: -11 crouched, else -1
        cp 4                    ; on walk phases with bit 1). Each variant a head (tools/msxsprites.py ST3_VARIANTS:
        jr z,s3f1               ; 0 lift 0, 1 lift -1, 2 crouched), mapped as spr_hb: its ids 252-254 the torsos,
        ld a,(r_walk)           ; its ids 0-251 the delta's (msx/far4.asm x_map_set maps the delta's again at the
        and 2                   ; next map); r_body $1C, a whole-body slot no set converts, so robo_frames_comp
        rrca                    ; keeps r_comp
        ld b,a
s3f1:
        if V9K == 0             ; (m2a) the V9990 edition: spr_hb stays SPR_BANK (SPD a stub; no V9958 head)
        ld a,SPD_S3B
        add a,b
        ld (spr_hb),a
        endif
        ld a,(ST3_W)
        cp 3
        ret nc                  ; (FFh: his death asked)
        add a,252
        ld (r_comp),a
        ld a,01Ch
        ld (r_body),a
        ret
        endif
st3_need:  db 4, 6, 8, 10       ; $17FA0's presses by tools/spawnlist.py's DIFF (0 Easy, 1 Normal, 2 Hard, 3 Hardest)

