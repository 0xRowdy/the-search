# How to put the project on Zooniverse

For the owner. **17 steps, most of them a minute or two.** You can stop after each one, because Zooniverse saves what you type. Zooniverse does not list the project, so only people who have the link will find it.

We have no account there, so we have tried none of this. The names of buttons come from [Zooniverse's help](https://help.zooniverse.org/getting-started/) and from [the program of its website](https://github.com/zooniverse/Panoptes-Front-End/tree/main/app/pages/lab), read on 2026-12-30. If you see something else, stop and ask us.

**You need**

- the folder that we give you, with `upload` (120 pictures and `manifest.csv`) and `explain` (six pictures). It is not on GitHub.
- [texts.md](texts.md). A number like **text 3** means the box with that number.

**Never put these on Zooniverse:** `key.json`, `light.json` and the file with the seed. We keep them until the round is over.

## Build it (about 20 minutes)

1. **Make an account** on [zooniverse.org](https://www.zooniverse.org), or log in. *Your login name becomes a part of the project's address, and everybody can see it. Choose one that you want to show.*
2. **Open [zooniverse.org/lab](https://www.zooniverse.org/lab)** and click "Create a new project". A window asks for three things: texts 1, 2 and 3. Click "Create project". *You see the page of your project, with a list on the left. Everything below is in that list.*
3. **"About":** put text 4 under Research and text 5 under FAQ. Under Team write what you like about yourself, or that The Search is an open project.
4. **"Subject Sets":** click "New subject set" and name it `Pilot 1`. Open the folder `upload`, select all 121 files and drag them onto the field. *The button says "Upload 120 new subjects".* Click it and wait. *Then you see "This set contains 120 subjects".*
5. **"Tutorial":** click "Build a tutorial", then "Add a step". Paste step 1 of text 7.
6. **Add the other seven steps** in the same way. For steps 2 to 7 choose the picture with "Select media" too.
7. **"Workflows":** click "New workflow", name it `What does the light do?` and click "Add". *Behind the name you see a number after a `#`. Write it down: we need it to count.*
8. **The question,** on the same page. If there is no task yet, click "Add a task" and "Question". Paste main text and help text of text 6.
9. **The choices.** Paste the four of text 6, each into its own field. "+" adds a field. Tick "Required", and leave "Multiple" empty.
10. **Further down on the same page:**
    - "Associated subject sets": tick `Pilot 1`.
    - "Associated tutorial": choose the one you made.
    - "Hide classification summaries": tick it.
    - "Subject retirement": "Classification count", **6**. *Five votes count. Zooniverse also counts votes without an account, and we do not. The sixth makes up for one of these.*

## Try it (10 minutes, and then a few days)

11. **"Visibility":** choose "Public" and leave "Development". *A new project cannot be made private any more. But only people who have the link will find it.* On the page "Workflows" tick "Active".
12. **Click "View project"** and answer one picture. *You see the tutorial, a picture and four answers. After you click "Done" the next one comes.* Then stop, because you do not vote yourself.
13. **Ask two people who do not know the program** to do ten pictures, and to tell you what they did not understand. *They cannot be among the voters later: Zooniverse remembers what somebody has seen, and does not count that again.*
14. **Tell us** what they said, and give us the number of step 7. We change the texts if we have to. We also tell you whether two of us, who do not know the answers, got enough of the 45 test pictures right. **If not, do not start.** Then the question is wrong, not the people.

## The round (four weeks)

15. **"Visibility": choose "Live".** Write down the day and the time, and send them to us. *From now on votes count, and the question is locked. Do not switch back to "Development": what comes in then does not count.*
16. **Ask 6 to 10 people, one by one,** with text 8. Copy the address from "View project".
17. **Once a week: "Data Exports", "Request new classification export".** *An email comes when the file is ready. They make at most one a day.* Send us the file, and do not put it anywhere else: it holds the login names. We tell you how many votes are in and which pictures lack some, but not what people said.

## The end

- **After four weeks, or when each picture has five votes:** get the file once more, and take the tick away from "Active". We count, and we put text 9 together for you.
- **After two weeks with fewer than 300 of the 600 votes:** we stop and publish what we have.
- **If somebody writes to you about a picture:** thank them, and say that you talk about it when the round is over.
- **Leave "Talk" as it is.** If people discuss pictures there, five answers are no longer five.
- **You do not need** "Apply for review". That is for projects that want to be on Zooniverse's list.
- **Is a banner there** that says that Zooniverse has not reviewed the project? That is right.

## Where this comes from

| What we say | Source |
|---|---|
| A public project that is not reviewed is not listed, and has a banner | [Policies](https://help.zooniverse.org/getting-started/lab-policies/) |
| Pictures come by chance, and only those that somebody has not seen | [Subject selection](https://help.zooniverse.org/next-steps/subject-selection/) |
| At most one file of votes a day, and an email | [Getting started, Data Exports](https://help.zooniverse.org/getting-started/) |
| New projects cannot be private; in development nothing retires | [`visibility.cjsx`](https://github.com/zooniverse/Panoptes-Front-End/blob/main/app/pages/lab/visibility.cjsx) |
| Only a live project counts votes | [`classification_count_worker.rb`](https://github.com/zooniverse/panoptes/blob/master/app/workers/classification_count_worker.rb) |
| Votes without an account count, and a second look does not | [`classification_lifecycle.rb`](https://github.com/zooniverse/panoptes/blob/master/lib/classification_lifecycle.rb) |
