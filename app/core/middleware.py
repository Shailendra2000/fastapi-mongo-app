from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import time
import json
import logging

logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address)

def setup_middleware(app: FastAPI):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        
        log_data = {
            "timestamp": time.time(),
            "ip": get_remote_address(request),
            "method": request.method,
            "endpoint": str(request.url),
            "query": dict(request.query_params),
            "responseStatus": response.status_code,
            "duration": f"{process_time * 1000:.2f} ms",
        }
        
        logger.info(json.dumps(log_data, indent=2))
        
        return response