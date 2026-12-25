"""Review swarm for the v10 edition.

Each module in this package is one reviewer, modelled on a persona from this
repository's own agent roster (see PERSONA in each file). A reviewer reads the
rendered PDF, the rebuilt item set, or both, and returns findings — it does not
fix anything. `swarm.py` runs them in parallel and aggregates.

Severity scale:
  critical  a claim the edition makes is false, or the artefact is broken
  high      a defect a careful reader would notice and a reviewer would reject
  medium    a quality gap that costs the reader something real
  low       polish
"""

from .base import Context, Finding  # noqa: F401
