// Pure astronomical coordinate parsing, formatting, and angular separation utilities.

const DEG2RAD = Math.PI / 180;
const RAD2DEG = 180 / Math.PI;

/**
 * Parse a user search query to see if it specifies sky coordinates (RA, Dec).
 * Supports:
 *   - Sexagesimal with colons: "16:21:47.3 -22:53:11", "16:21:47 +22:53:11.2"
 *   - Sexagesimal with h/m/s d/m/s: "16h21m47.3s -22d53m11s"
 *   - Space-separated sexagesimal: "16 21 47.3 -22 53 11"
 *   - Decimal degrees: "245.447 -22.886" or "245.447, -22.886"
 * Returns { raDeg, decDeg, format } or null if not a coordinate query.
 */
export function parseCoordinateQuery(raw) {
  if (!raw || typeof raw !== 'string') return null;
  const s = raw.trim().replace(/[−–—]/g, '-').replace(/\s*,\s*/g, ' ').replace(/\s+/g, ' ');
  if (!s) return null;

  // 1. Colon or hms/dms sexagesimal: e.g. 16:21:47.3 -22:53:11 or 16h21m47s -22d53m11s
  const sexaRe = /^(\d{1,2})[:h\s](\d{1,2})(?:[:m\s](\d{1,2}(?:\.\d+)?))?s?\s+([+-]?\d{1,2})[:d\s](\d{1,2})(?:[:m\s](\d{1,2}(?:\.\d+)?))?s?$/i;
  const mSexa = s.match(sexaRe);
  if (mSexa) {
    // Require at least one separator cue (: / h / d) OR 6 space-separated tokens so "12 34" isn't misread
    const hasCue = /[:hd]/i.test(s) || (mSexa[3] !== undefined && mSexa[6] !== undefined);
    if (hasCue) {
      const raH = Number(mSexa[1]);
      const raM = Number(mSexa[2]);
      const raS = mSexa[3] ? Number(mSexa[3]) : 0;
      const decStr = mSexa[4];
      const decSign = decStr.startsWith('-') ? -1 : 1;
      const decD = Math.abs(Number(decStr));
      const decM = Number(mSexa[5]);
      const decS = mSexa[6] ? Number(mSexa[6]) : 0;

      if (
        raH >= 0 && raH < 24 && raM >= 0 && raM < 60 && raS >= 0 && raS < 60 &&
        decD >= 0 && decD <= 90 && decM >= 0 && decM < 60 && decS >= 0 && decS < 60
      ) {
        const raDeg = (raH + raM / 60 + raS / 3600) * 15;
        const decDeg = decSign * (decD + decM / 60 + decS / 3600);
        if (Math.abs(decDeg) <= 90) {
          return { raDeg, decDeg, format: 'sexagesimal' };
        }
      }
    }
  }

  // 2. Decimal degrees: two finite numbers, at least one with a decimal point or explicit +/- sign on dec
  const decRe = /^([+-]?\d{1,3}(?:\.\d+)?)\s+([+-]?\d{1,2}(?:\.\d+)?)$/;
  const mDec = s.match(decRe);
  if (mDec) {
    const hasDecimalOrSign = mDec[1].includes('.') || mDec[2].includes('.') || /^[+-]/.test(mDec[2]);
    if (hasDecimalOrSign) {
      const raDeg = Number(mDec[1]);
      const decDeg = Number(mDec[2]);
      if (Number.isFinite(raDeg) && Number.isFinite(decDeg) && raDeg >= 0 && raDeg <= 360 && decDeg >= -90 && decDeg <= 90) {
        return { raDeg: raDeg % 360, decDeg, format: 'decimal' };
      }
    }
  }

  return null;
}

/**
 * Great-circle angular separation in arcminutes (exact Vincenty formula).
 */
export function angularSeparationArcmin(ra1Deg, dec1Deg, ra2Deg, dec2Deg) {
  const r1 = ra1Deg * DEG2RAD;
  const d1 = dec1Deg * DEG2RAD;
  const r2 = ra2Deg * DEG2RAD;
  const d2 = dec2Deg * DEG2RAD;
  const dr = r2 - r1;
  const sinD1 = Math.sin(d1), cosD1 = Math.cos(d1);
  const sinD2 = Math.sin(d2), cosD2 = Math.cos(d2);
  const sinDr = Math.sin(dr), cosDr = Math.cos(dr);

  const a = cosD2 * sinDr;
  const b = cosD1 * sinD2 - sinD1 * cosD2 * cosDr;
  const num = Math.hypot(a, b);
  const den = sinD1 * sinD2 + cosD1 * cosD2 * cosDr;
  return Math.atan2(num, den) * RAD2DEG * 60;
}

export function formatRA(deg, secDigits = 2) {
  if (deg === null || deg === undefined || !Number.isFinite(Number(deg))) return '—';
  const n = ((Number(deg) % 360) + 360) % 360;
  const hours = n / 15;
  const scale = 10 ** secDigits;
  const ticks = Math.round(hours * 3600 * scale) % (24 * 3600 * scale);
  const hh = Math.floor(ticks / (3600 * scale));
  const mm = Math.floor(ticks / (60 * scale)) % 60;
  const ss = (ticks % (60 * scale)) / scale;
  const ssStr = secDigits > 0 ? ss.toFixed(secDigits).padStart(3 + secDigits, '0') : String(Math.round(ss)).padStart(2, '0');
  return `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}:${ssStr}`;
}

export function formatDec(deg, secDigits = 1) {
  if (deg === null || deg === undefined || !Number.isFinite(Number(deg))) return '—';
  const n = Number(deg);
  const sign = n < 0 || Object.is(n, -0) ? '−' : '+';
  const scale = 10 ** secDigits;
  const ticks = Math.round(Math.abs(n) * 3600 * scale);
  const dd = Math.floor(ticks / (3600 * scale));
  const mm = Math.floor(ticks / (60 * scale)) % 60;
  const ss = (ticks % (60 * scale)) / scale;
  const ssStr = secDigits > 0 ? ss.toFixed(secDigits).padStart(3 + secDigits, '0') : String(Math.round(ss)).padStart(2, '0');
  return `${sign}${String(dd).padStart(2, '0')}:${String(mm).padStart(2, '0')}:${ssStr}`;
}

export function formatCoordPair(raDeg, decDeg, raDigits = 1, decDigits = 0) {
  if (!Number.isFinite(Number(raDeg)) || !Number.isFinite(Number(decDeg))) return '—';
  return `${formatRA(raDeg, raDigits)} ${formatDec(decDeg, decDigits)}`;
}

export function formatCoordPairAscii(raDeg, decDeg, raDigits = 2, decDigits = 1) {
  if (!Number.isFinite(Number(raDeg)) || !Number.isFinite(Number(decDeg))) return '';
  return `${formatRA(raDeg, raDigits)} ${formatDec(decDeg, decDigits).replace('−', '-')}`;
}

export function formatSeparation(arcmin) {
  if (!Number.isFinite(arcmin)) return '';
  if (arcmin < 1) return `${(arcmin * 60).toFixed(1)}″`;
  if (arcmin < 60) return `${arcmin.toFixed(2)}′`;
  return `${(arcmin / 60).toFixed(2)}°`;
}
