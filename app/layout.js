import "./Styles.css";

export const metadata = {
  title: "Saumya Trivedi - Portfolio",
  description: "How to use this template:

1\. Be sure to have one or more project or side project that have image or video attachments on your [Read.cv](http://read.cv/) profile. This template won’t work without them.

2\. When your profile is set up, click install on this template and open it in your dashboard.

3\. Open your new site from the dashboard and personalize the site settings (title, description, thumbnail).

Need help modifying this template? Message me on [Discord in our #sites-beta channel](https://discord.gg/jWCTuJ5B).

\---

Mexico City features a visually rich masonry grid for each of your projects and side projects. It also features a separate information page which displays your bio and contact information.

This template would be best used for those looking for a portfolio site that features project details with a large visual display of images and videos.

The template features light and dark mode, along with easy to use CSS variables for tweaking color and typography.

The content in this demo features the work of Mexico City based motion and visual designer [Ana Malai](https://read.cv/anainsomnia). Make sure to check out her incredibly vibrant work!

This is the regular version of Mexico City, you can try [monospaced](https://read.cv/sites/templates/lnpsuqmpy) or [serif](https://read.cv/sites/templates/np291mdir) version as well.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        {children}
      </body>
    </html>
  );
}
