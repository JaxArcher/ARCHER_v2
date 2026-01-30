"""
Observer Manager
Orchestrates the continuous (Tier 0) and semantic (Tier 1) monitoring loops.
"""

import asyncio
import logging
from typing import Optional

from .tier0_continuous import Tier0Loop
from .tier1_semantic import Tier1Loop
from src.memory.memory_manager import MemoryManager

class ObserverManager:
    """
    Manages the lifecycle of monitoring loops.
    """
    
    def __init__(self, memory_manager: MemoryManager = None):
        self.logger = logging.getLogger("ObserverManager")
        self.running = False
        
        # Initialize Loops
        self.tier0 = Tier0Loop()
        self.tier1 = Tier1Loop(memory_manager)
        
        # Background Tasks
        self._t0_task: Optional[asyncio.Task] = None
        self._t1_task: Optional[asyncio.Task] = None

    async def start(self):
        """Start all monitoring loops"""
        if self.running:
            self.logger.warning("Observer System already running")
            return

        self.running = True
        self.logger.info("Starting Observer System...")
        
        # Start loops as background tasks
        self._t0_task = asyncio.create_task(self._run_tier0())
        self._t1_task = asyncio.create_task(self._run_tier1())
        
    async def stop(self):
        """Stop all monitoring loops"""
        self.running = False
        self.logger.info("Stopping Observer System...")
        
        if self._t0_task:
            self._t0_task.cancel()
        if self._t1_task:
            self._t1_task.cancel()
            
        try:
            await asyncio.gather(self._t0_task, self._t1_task, return_exceptions=True)
        except:
            pass
            
    async def _run_tier0(self):
        """Tier 0 Loop (30s interval)"""
        self.logger.info("Tier 0 Loop Started (30s)")
        while self.running:
            try:
                await self.tier0.scan()
                await asyncio.sleep(30)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in Tier 0 Loop: {e}")
                await asyncio.sleep(5) # Backoff

    async def _run_tier1(self):
        """Tier 1 Loop (5m interval)"""
        self.logger.info("Tier 1 Loop Started (5m)")
        while self.running:
            try:
                await self.tier1.analyze()
                await asyncio.sleep(300) # 5 minutes
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in Tier 1 Loop: {e}")
                await asyncio.sleep(60) # Backoff
