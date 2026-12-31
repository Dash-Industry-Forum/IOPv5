"""Minimal ISO base media file format box reader for the Part 12 proof of concept.

Reads only what the on-demand checks need: the top-level box list, `sidx`, and the track
identifier and media timescale from `moov`. Standard library only. Field layouts follow the
public box syntax as implemented by common open-source tools; nothing here is copied from
ISO/IEC text.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

CONTAINERS = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"mvex", b"moof", b"traf", b"edts", b"dinf"}


class BoxError(ValueError):
    """The bytes do not form a well-formed box sequence."""


@dataclass
class Box:
    type: str
    offset: int          # file offset of the first byte of the box header
    size: int            # total size including the header
    header: int          # header length (8 or 16)
    children: list["Box"] = field(default_factory=list)

    @property
    def end(self) -> int:
        return self.offset + self.size

    @property
    def payload(self) -> int:
        return self.offset + self.header


def parse_boxes(data: bytes, start: int = 0, end: int | None = None, depth: int = 0) -> list[Box]:
    """Parse the boxes in data[start:end]; descend into known container boxes."""
    end = len(data) if end is None else end
    boxes, pos = [], start
    while pos < end:
        if end - pos < 8:
            raise BoxError(f"{end - pos} trailing byte(s) at offset {pos}")
        size, btype = struct.unpack_from(">I4s", data, pos)
        header = 8
        if size == 1:
            if end - pos < 16:
                raise BoxError(f"truncated largesize at offset {pos}")
            size = struct.unpack_from(">Q", data, pos + 8)[0]
            header = 16
        elif size == 0:
            size = end - pos
        if size < header or pos + size > end:
            raise BoxError(f"box '{btype.decode('latin-1')}' at offset {pos} has size {size} beyond its parent")
        box = Box(btype.decode("latin-1"), pos, size, header)
        if btype in CONTAINERS and depth < 8:
            box.children = parse_boxes(data, pos + header, pos + size, depth + 1)
        boxes.append(box)
        pos += size
    return boxes


def find(boxes: list[Box], path: str) -> list[Box]:
    """All boxes matching a slash-separated path such as 'moov/trak/mdia/mdhd'."""
    first, _, rest = path.partition("/")
    hits = [b for b in boxes if b.type == first]
    if not rest:
        return hits
    return [h for b in hits for h in find(b.children, rest)]


@dataclass
class SidxReference:
    reference_type: int
    referenced_size: int
    subsegment_duration: int
    starts_with_sap: int
    sap_type: int
    sap_delta_time: int


@dataclass
class Sidx:
    offset: int
    end: int
    version: int
    reference_id: int
    timescale: int
    earliest_presentation_time: int
    first_offset: int
    references: list[SidxReference]


def read_sidx(data: bytes, box: Box) -> Sidx:
    p = box.payload
    version = data[p]
    p += 4
    reference_id, timescale = struct.unpack_from(">II", data, p)
    p += 8
    if version == 0:
        ept, first_offset = struct.unpack_from(">II", data, p)
        p += 8
    else:
        ept, first_offset = struct.unpack_from(">QQ", data, p)
        p += 16
    p += 2  # reserved
    (count,) = struct.unpack_from(">H", data, p)
    p += 2
    if p + 12 * count > box.end:
        raise BoxError(f"sidx at offset {box.offset} declares {count} references but is too short")
    refs = []
    for _ in range(count):
        a, duration, c = struct.unpack_from(">III", data, p)
        p += 12
        refs.append(SidxReference(a >> 31, a & 0x7FFFFFFF, duration, c >> 31, (c >> 28) & 0x7, c & 0x0FFFFFFF))
    return Sidx(box.offset, box.end, version, reference_id, timescale, ept, first_offset, refs)


def full_box_field(data: bytes, box: Box, v0_offset: int, v1_offset: int) -> int:
    """A 32-bit field of a FullBox whose position depends on the version (offsets after version/flags)."""
    version = data[box.payload]
    off = box.payload + 4 + (v1_offset if version == 1 else v0_offset)
    return struct.unpack_from(">I", data, off)[0]


def track_ids(data: bytes, boxes: list[Box]) -> list[int]:
    # tkhd: v0 creation(4) modification(4) track_ID; v1 creation(8) modification(8) track_ID
    return [full_box_field(data, b, 8, 16) for b in find(boxes, "moov/trak/tkhd")]


def media_timescales(data: bytes, boxes: list[Box]) -> list[int]:
    # mdhd: v0 creation(4) modification(4) timescale; v1 creation(8) modification(8) timescale
    return [full_box_field(data, b, 8, 16) for b in find(boxes, "moov/trak/mdia/mdhd")]
