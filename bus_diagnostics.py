"""CAN frame inventory and signal plausibility diagnostics."""

from collections import Counter
from can_codec import decode

def analyze(data):
    by_id=Counter()
    decoded,errors=[],[]
    for index,frame in enumerate(data["frames"]):
        identifier=frame["id"]
        by_id[str(identifier)]+=1
        try:
            raw=bytes.fromhex(frame["hex"])
            if identifier!=801: raise ValueError("Unconfigured identifier")
            signals=decode(raw)
            decoded.append({"index":index,"signals":signals})
        except (ValueError,TypeError,IndexError) as exc:
            errors.append({"index":index,"reason":type(exc).__name__})
    return {"frame_ids":dict(by_id),"decoded":decoded,"invalid":errors,"valid_ratio":len(decoded)/max(1,len(data["frames"]))}
