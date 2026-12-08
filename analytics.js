(function () {
  "use strict";

  var TOKEN = "phc_sQ9ZP54aKp37shWTNJ26vcsKjBcSPPLEsF6V3TqevxXc";
  var HOST = "https://us.i.posthog.com";

  !(function (t, e) {
    var o, n, p, r;
    e.__SV ||
      ((window.posthog = e),
      (e._i = []),
      (e.init = function (i, s, a) {
        function g(t, e) {
          var o = e.split(".");
          2 == o.length && ((t = t[o[0]]), (e = o[1])),
            (t[e] = function () {
              t.push([e].concat(Array.prototype.slice.call(arguments, 0)));
            });
        }
        ((p = t.createElement("script")).type = "text/javascript"),
          (p.crossOrigin = "anonymous"),
          (p.async = !0),
          (p.src = s.api_host.replace(".i.posthog.com", "-assets.i.posthog.com") + "/static/array.js"),
          (r = t.getElementsByTagName("script")[0]).parentNode.insertBefore(p, r);
        var u = e;
        for (
          void 0 !== a ? (u = e[a] = []) : (a = "posthog"),
            u.people = u.people || [],
            u.toString = function (t) {
              var e = "posthog";
              return "posthog" !== a && (e += "." + a), t || (e += " (stub)"), e;
            },
            u.people.toString = function () {
              return u.toString(1) + ".people (stub)";
            },
            o =
              "init capture register register_once unregister opt_in_capturing opt_out_capturing has_opted_in_capturing has_opted_out_capturing reset identify alias setPersonProperties".split(
                " "
              ),
            n = 0;
          n < o.length;
          n++
        )
          g(u, o[n]);
        e._i.push([i, s, a]);
      }),
      (e.__SV = 1));
  })(document, window.posthog || []);

  var host = (window.location && window.location.hostname) || "";
  var isLocal = host === "localhost" || host === "127.0.0.1" || host === "";

  window.posthog.init(TOKEN, {
    api_host: HOST,
    person_profiles: "identified_only",
    capture_pageview: true,
    capture_pageleave: true
  });

  var superProps = {
    app_id: "aerooral",
    app_name: "DPE True",
    platform: "web",
    site_host: host || "unknown",
    env: isLocal ? "debug" : "release"
  };

  try {
    var params = new URLSearchParams(window.location.search || "");
    ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"].forEach(function (key) {
      var val = params.get(key);
      if (val && val.trim()) {
        superProps[key] = val.trim();
      }
    });
  } catch (_) {}

  window.posthog.register(superProps);

  window.DpeTrack = function (eventName, props) {
    try {
      if (window.posthog && typeof window.posthog.capture === "function") {
        window.posthog.capture(eventName, props || {});
      }
    } catch (_) {}
  };

  function inferSection(anchor) {
    if (!anchor || !anchor.closest) return "page";
    if (anchor.closest(".sticky-cta-bar")) return "sticky_bar";
    if (anchor.closest(".acs-cta-card")) return "acs_answer_cta";
    if (anchor.closest("#simModal")) return "modal";
    if (anchor.closest("#decodedSummary")) return "decoded_summary";
    if (anchor.closest(".cta-banner")) return "cta_banner";
    if (anchor.closest(".hero")) return "hero";
    if (anchor.closest("header")) return "header";
    if (anchor.closest("footer")) return "footer";
    var sec = anchor.closest("section[id], div[id]");
    return sec && sec.id ? sec.id : "page";
  }

  function initStickyCtaBar() {
    var bar = document.querySelector(".sticky-cta-bar");
    if (!bar) return;
    try {
      if (window.sessionStorage && window.sessionStorage.getItem("aerodpe_sticky_dismissed") === "1") {
        bar.setAttribute("hidden", "");
        return;
      }
    } catch (_e) {}
    var dismissBtn = bar.querySelector(".sticky-cta-dismiss");
    if (dismissBtn) {
      dismissBtn.addEventListener("click", function () {
        bar.setAttribute("hidden", "");
        try {
          if (window.sessionStorage) window.sessionStorage.setItem("aerodpe_sticky_dismissed", "1");
        } catch (_e) {}
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initStickyCtaBar);
  } else {
    initStickyCtaBar();
  }

  document.addEventListener("click", function (ev) {
    var target = ev.target && ev.target.closest ? ev.target.closest('a[href*="apps.apple.com/app/id6842347972"]') : null;
    if (!target) return;
    window.DpeTrack("web_appstore_cta_clicked", {
      cta_text: (target.textContent || "").replace(/\s+/g, " ").trim().slice(0, 120),
      cta_href: target.getAttribute("href") || "",
      cta_section: inferSection(target),
      page_path: (window.location && window.location.pathname) || "/"
    });
  });
})();
