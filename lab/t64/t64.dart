// T64: D6 (dmrtd EC point coordinates not left-padded to field size), deterministic check.
// For each curve, find the smallest scalar k whose point kG has an x-coordinate with a leading zero byte, and the
// smallest whose y-coordinate has one, then encode the point with dmrtd's own ECDHPace.ecPointToList (the path for
// the public keys sent in General Authenticate and for the shared secret's x used as the KDF seed).
// Verdict per curve: D6_PRESENT if a coordinate comes out shorter than the field, D6_ABSENT if every coordinate has
// the field length.
import 'package:dmrtd/src/proto/ecdh_pace.dart';
import 'package:pointycastle/export.dart';

void main() {
  for (final name in ['secp256r1', 'brainpoolp256r1', 'brainpoolp384r1']) {
    final dom = ECDomainParameters(name);
    final flen = (dom.curve.fieldSize + 7) ~/ 8;
    final lim = BigInt.one << (8 * (flen - 1));
    BigInt? kx, ky;
    for (var k = BigInt.one; kx == null || ky == null; k += BigInt.one) {
      final p = (dom.G * k)!;
      if (kx == null && p.x!.toBigInteger()! < lim) kx = k;
      if (ky == null && p.y!.toBigInteger()! < lim) ky = k;
    }
    var present = false;
    for (final e in [['x', kx], ['y', ky]]) {
      final p = (dom.G * (e[1] as BigInt))!;
      final enc = ECDHPace.ecPointToList(point: p);
      final xl = enc.xBytes.length, yl = enc.yBytes.length, tl = enc.toBytes().length;
      if (xl != flen || yl != flen) present = true;
      print('T64 $name field=$flen leading-zero-${e[0]} k=${e[1]} xBytes=$xl yBytes=$yl toBytes=$tl');
    }
    print('T64 $name verdict=${present ? "D6_PRESENT" : "D6_ABSENT"}');
  }
}
