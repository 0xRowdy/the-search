# How to put the project on Zooniverse

For the owner. **18 steps, most of them a minute or two.** You can stop after each one, because Zooniverse saves what you type. Zooniverse does not list the project, so hardly anybody will find it without the link. But whoever does can open it.

We have no account there, so we have tried none of this. The names of buttons come from [Zooniverse's help](https://help.zooniverse.org/getting-started/) and from the program of its website ([lab](https://github.com/zooniverse/Panoptes-Front-End/tree/main/app/pages/lab), and [lab-fem](https://github.com/zooniverse/Panoptes-Front-End/tree/main/app/pages/lab-fem) for new projects), read on 2026-12-30. If you see something else, stop and ask us.

**You need**

- the folder that we give you, with `upload` (120 pictures and `manifest.csv`) and `explain` (six pictures). It is not on GitHub.
- [texts.md](texts.md). A number like **text 3** means the box with that number.

**Do the steps yourself, and give your password to nobody, us included.** Zooniverse [does not allow AI agents](https://www.zooniverse.org/about/ai-ethics) to use an account.

**Never put these on Zooniverse:** `key.json`, `light.json` and the file with the seed. We keep them until the round is over.

## Build it (about 20 minutes)

1. **Make an account** on [zooniverse.org](https://www.zooniverse.org), or log in. *Your login name becomes a part of the project's address, and everybody can see it. Choose one that you want to show.*
2. **Open [zooniverse.org/lab](https://www.zooniverse.org/lab)** and click "Create a new project". A window asks for three things: texts 1, 2 and 3. *Text 3 says that AI agents wrote these texts. [Zooniverse wants to know that](https://help.zooniverse.org/next-steps/ai-ethics/).* **These words speak for you. Read them, and change them if they are not right.** Click "Create project". *You see the page of your project, with a list on the left. Everything below is in that list.*
3. **"About":** put text 4 under Research and text 5 under FAQ. *Text 4 says that we see the login names, and text 5 what AI does here.* **These words speak for you. Read them, and change them if they are not right.** Under Team write what you like about yourself, or that The Search is an open project.
4. **"Subject Sets":** click "New subject set" and name it `Pilot 1`. Open the folder `upload`, select all 121 files and drag them onto the field. *Above the button you see "manifest.csv (120 subjects)", and the button says "Upload 120 new subjects". If you see anything else, stop.* Click it and wait. *Then you see "This set contains 120 subjects".*
5. **"Tutorial":** click "Build a tutorial", then "Add a step". Paste step 1 of text 7.
6. **Add the other seven steps** in the same way. For steps 2 to 7 choose the picture with "Select media" too. Wait ten seconds before you close the page. *It saves a little after the last key.*
7. **"Workflows":** click "New workflow", name it `Trial` and click "Add". *Behind the name you see a number after a `#`. Write it down: we need it to try the count. The round gets another workflow, in step 15.*
8. **The question,** on the same page. If there is no task yet, click "Add a task" and "Question". Paste main text and help text of text 6.
9. **The choices.** Paste the four of text 6, each into its own field. "+" adds a field. Tick "Required", and leave "Allow multiple" empty.
10. **Further down on the same page:**
    - "Associated subject sets": tick `Pilot 1`.
    - "Associated tutorial": choose the one you made.
    - "Subject retirement": "Classification count", **6**. *Five votes count. Zooniverse also counts votes without an account, and we do not. The sixth makes up for one of these.*

## Try it (10 minutes, and then a few days)

11. **"Visibility":** choose "Public" and leave "Development". *A new project cannot be made private any more.* On the page "Workflows" see that "Active" is ticked.
12. **Click "View project", then "Classify",** and answer one picture. *You see the tutorial, a picture and four answers. After you click "Done" the next one comes.* Then stop, because you do not vote yourself.
13. **Ask two people who do not know the program.** Send them the address that you see after "View project". Ask them to log in, to do ten pictures, and to tell you what they did not understand. Ask them too whether they can read the small pictures in the tutorial. *They cannot be among the voters later, because they have seen some of the pictures.*
14. **Tell us** what they said, and give us the number of step 7. Get the file with their votes as well, as in step 18, and send it to us: we try our counting on it. We change the texts if we have to. Then put the new ones in before you go on. We also tell you whether two of us, who do not know the answers, got enough of the 45 test pictures right. **If not, do not start.** Then the question is wrong, not the people.
15. **Make a fresh copy for the round.** *Once the project is live, Zooniverse adds the votes of the trial to the six. A copy begins at zero.* Open the workflow `Trial` and click the sign with two sheets behind its number ("Copy workflow"). Name it `What does the light do?` and click "Add". On the page of the copy tick `Pilot 1` and choose the tutorial again, as in step 10, and see that the 6 is still there. **Write down the new number and send it to us. This is the one that we count.** Then go to "Workflows", tick "Active" at `What does the light do?`, and take the tick away from `Trial`. *A copy begins without the tick.* Click "View project" and "Classify" once more. *You should see a picture, and "Tutorial" next to the question.* **Answer nothing this time,** because that vote would count towards the six.

## The round (four weeks)

16. **"Visibility": choose "Live".** Write down the day, the time and your time zone, and send them to us. *From now on the question is locked. Do not switch back to "Development": then no picture is ever finished.*
17. **Ask 6 to 10 people, one by one,** with text 8. Copy the address from "View project". If somebody is under 16, a parent has to make the account with them.
18. **Once a week: "Data Exports", "Request new classification export".** *An email comes when the file is ready. They make at most one a day.* Send us the file, and do not put it anywhere else: it holds the login names. We tell you how many votes are in and which pictures lack some, but not what people said.

## The end

- **After four weeks, or when each picture has five votes:** get the file once more. We count, and we put text 9 together for you. Leave "Active" ticked, because Zooniverse asks for one active workflow. What comes in later does not count.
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
| Only in a live project are pictures finished, but then the votes of the trial count as well | [`classification_count_worker.rb`](https://github.com/zooniverse/panoptes/blob/master/app/workers/classification_count_worker.rb), [`subject_workflow_counter.rb`](https://github.com/zooniverse/panoptes/blob/master/app/counters/subject_workflow_counter.rb) |
| A copy of a workflow keeps the question and the number of votes, but not the pictures, the tutorial and the tick at "Active" | [`workflow_copier.rb`](https://github.com/zooniverse/panoptes/blob/master/lib/workflow_copier.rb) |
| At least one workflow should stay active | [`workflows.jsx`](https://github.com/zooniverse/Panoptes-Front-End/blob/main/app/pages/lab/workflows.jsx) |
| Votes without an account count, and a second look does not | [`classification_lifecycle.rb`](https://github.com/zooniverse/panoptes/blob/master/lib/classification_lifecycle.rb) |
