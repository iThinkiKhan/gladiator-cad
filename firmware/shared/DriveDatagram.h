#pragma once

#include "ControlDatagram.h"

// Gladiator C6 field UDP extension. The existing mast and poll frames are unchanged.
namespace drivegram {
constexpr uint8_t pollKind = 2, legacyCommandKind = 3, commandKind = 4, statusKind = 0x81;
constexpr size_t legacyCommandSize = 33, commandSize = 34, statusSize = 28;
constexpr uint8_t minPower = 25, powerStep = 25, defaultPower = 50, maxPower = 100;
constexpr uint32_t maxSampleAgeMs = 300;  // Matches the S3 receiver's own observation limit.

enum Operation : uint8_t { Stop = 0, Arm = 1, Drive = 2 };
enum Flag : uint16_t { Fresh = 1, Armable = 2, Armed = 4, Inhibited = 8, MastLocked = 16, PowerSelectable = 32, MastControlAvailable = 64,
    ModeSelectable = 128, HeadingHold = 1024 };
// Same values as drive::Mode on the S3. The robot reports the mode it is really using.
enum class DriveMode : uint8_t { Manual = 0, Assisted = 1, Precision = 2 };
constexpr unsigned modeShift = 8;  // Two flag bits, 256 and 512.
inline uint16_t modeFlags(uint8_t mode) { return uint16_t((mode & 3) << modeShift); }
inline DriveMode modeOf(uint16_t flags) { return static_cast<DriveMode>((flags >> modeShift) & 3); }

inline bool mastCompatible(uint16_t flags) { return flags & (MastLocked | MastControlAvailable); }

struct Command {
    uint32_t gatewayBoot = 0, robotBoot = 0, epoch = 0, client = 0, sequence = 0, observedMs = 0;
    Operation operation = Stop;
    bool deadman = false;
    int8_t left = 0, right = 0;
    uint8_t power = minPower;
    DriveMode mode = DriveMode::Manual;
};

struct Status {
    uint16_t counter = 0, flags = 0;
    uint32_t gatewayBoot = 0, robotBoot = 0, epoch = 0, client = 0, s3Ms = 0;
};

inline size_t encode(const Command& c, uint16_t counter, uint8_t (&out)[commandSize]) {
    using namespace controlgram;
    header(out, commandKind, counter);
    put32(out + 6, c.gatewayBoot);
    put32(out + 10, c.robotBoot);
    put32(out + 14, c.epoch);
    put32(out + 18, c.client);
    put32(out + 22, c.sequence);
    put32(out + 26, c.observedMs);
    // Gateways before drive modes refuse any operation byte with the mode bits set.
    out[30] = static_cast<uint8_t>(c.operation) | (static_cast<uint8_t>(c.mode) << 4) | (c.deadman ? 0x80 : 0);
    out[31] = static_cast<uint8_t>(c.left);
    out[32] = static_cast<uint8_t>(c.right);
    out[33] = c.power;
    return commandSize;
}

inline bool decode(const uint8_t* in, size_t size, Command& c) {
    using namespace controlgram;
    if (!headed(in, size)) return false;
    const bool legacy = in[3] == legacyCommandKind && size == legacyCommandSize;
    if (!legacy && (in[3] != commandKind || size != commandSize)) return false;
    const uint8_t operation = in[30] & 0x4f, mode = (in[30] >> 4) & 3;
    if (operation > Drive || mode > 2) return false;
    c.mode = static_cast<DriveMode>(mode);
    c.operation = static_cast<Operation>(operation);
    c.deadman = in[30] & 0x80;
    c.left = static_cast<int8_t>(in[31]);
    c.right = static_cast<int8_t>(in[32]);
    c.power = legacy ? minPower : in[33];
    if (c.power < minPower || c.power > maxPower || c.power % powerStep ||
        c.left < -c.power || c.left > c.power || c.right < -c.power || c.right > c.power ||
        (c.deadman && c.operation != Drive) || (!c.deadman && (c.left || c.right))) return false;
    c.gatewayBoot = get32(in + 6);
    c.robotBoot = get32(in + 10);
    c.epoch = get32(in + 14);
    c.client = get32(in + 18);
    c.sequence = get32(in + 22);
    c.observedMs = get32(in + 26);
    return c.gatewayBoot && c.robotBoot && c.epoch && c.client && c.sequence;
}

inline void encode(const Status& s, uint8_t (&out)[statusSize]) {
    using namespace controlgram;
    header(out, statusKind, s.counter);
    put16(out + 6, s.flags);
    put32(out + 8, s.gatewayBoot);
    put32(out + 12, s.robotBoot);
    put32(out + 16, s.epoch);
    put32(out + 20, s.client);
    put32(out + 24, s.s3Ms);
}

inline bool decode(const uint8_t* in, size_t size, Status& s) {
    using namespace controlgram;
    if (size != statusSize || !headed(in, size) || in[3] != statusKind) return false;
    s.counter = get16(in + 4);
    s.flags = get16(in + 6);
    s.gatewayBoot = get32(in + 8);
    s.robotBoot = get32(in + 12);
    s.epoch = get32(in + 16);
    s.client = get32(in + 20);
    s.s3Ms = get32(in + 24);
    return true;
}

// A conservative relay filter. The receiver also validates the epoch, owner, sequence,
// observation age, battery state and watchdog in its own clock domain.
inline bool canRelay(const Command& c, const Status& s) {
    if (!(s.flags & Fresh) || c.gatewayBoot != s.gatewayBoot || c.robotBoot != s.robotBoot ||
        c.epoch != s.epoch || s.s3Ms - c.observedMs > maxSampleAgeMs) return false;
    const bool armed = s.flags & Armed;
    if (armed && c.client != s.client) return false;
    if (c.operation == Stop) return true;
    if (c.mode != DriveMode::Manual && !(s.flags & ModeSelectable)) return false;
    if (!mastCompatible(s.flags) || (s.flags & Inhibited)) return false;
    return c.operation == Arm ? !armed && (s.flags & Armable) : armed;
}
}
