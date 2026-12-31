// Command geosite writes a v2ray/xray geosite.dat from the *.geosite.src
// files produced by scripts/build.py.
//
// The file is a protobuf-encoded GeoSiteList (v2ray-core
// app/router/routercommon/common.proto):
//
//	message Domain      { Type type = 1; string value = 2; }
//	message GeoSite     { string country_code = 1; repeated Domain domain = 2; }
//	message GeoSiteList { repeated GeoSite entry = 1; }
//
// Domain.Type: Domain (root domain, matches the domain and its subdomains) = 2,
// Full (exact) = 3.
package main

import (
	"bufio"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

const (
	typeRootDomain = 2
	typeFull       = 3
)

var lists = []struct{ file, name string }{
	{"blocked", "IR-BLOCKED"},
	{"sanctioned", "IR-SANCTIONED"},
	{"all", "IR-RESTRICTED"},
}

func appendVarint(b []byte, v uint64) []byte {
	for v >= 0x80 {
		b = append(b, byte(v)|0x80)
		v >>= 7
	}
	return append(b, byte(v))
}

func appendTag(b []byte, field, wire int) []byte {
	return appendVarint(b, uint64(field<<3|wire))
}

func appendBytes(b []byte, field int, data []byte) []byte {
	b = appendTag(b, field, 2)
	b = appendVarint(b, uint64(len(data)))
	return append(b, data...)
}

func domainMessage(kind, value string) ([]byte, error) {
	var t uint64
	switch kind {
	case "suffix":
		t = typeRootDomain
	case "full":
		t = typeFull
	default:
		return nil, fmt.Errorf("unknown match type %q", kind)
	}
	var b []byte
	b = appendTag(b, 1, 0)
	b = appendVarint(b, t)
	b = appendBytes(b, 2, []byte(value))
	return b, nil
}

func readList(path string) ([]byte, int, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, 0, err
	}
	defer f.Close()
	var domains []byte
	count := 0
	sc := bufio.NewScanner(f)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" {
			continue
		}
		kind, value, ok := strings.Cut(line, ":")
		if !ok || value == "" {
			return nil, 0, fmt.Errorf("%s: bad line %q", path, line)
		}
		msg, err := domainMessage(kind, value)
		if err != nil {
			return nil, 0, fmt.Errorf("%s: %w", path, err)
		}
		domains = appendBytes(domains, 2, msg)
		count++
	}
	return domains, count, sc.Err()
}

func run(in, out string) error {
	var list []byte
	for _, l := range lists {
		domains, count, err := readList(filepath.Join(in, l.file+".geosite.src"))
		if err != nil {
			return err
		}
		site := appendBytes(nil, 1, []byte(l.name))
		site = append(site, domains...)
		list = appendBytes(list, 1, site)
		fmt.Printf("geosite %s: %d domain(s)\n", l.name, count)
	}
	return os.WriteFile(out, list, 0o644)
}

func main() {
	in := flag.String("in", "dist", "directory with *.geosite.src files")
	out := flag.String("out", "dist/geosite.dat", "output file")
	flag.Parse()
	if err := run(*in, *out); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
