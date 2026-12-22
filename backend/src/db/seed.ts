import { db, initializeDatabase } from './database';

export interface ChapterSeed {
  title: string;
  pdf: string;
}

export interface SubjectSeed {
  name: string;
  chapters: ChapterSeed[];
}

export const SYLLABUS_BY_CLASS: Record<string, SubjectSeed[]> = {
  semiClass8: [
    {
      name: "1. Marathi",
      chapters: [
        { title: "१. भारत देश महान (गीत)", pdf: "8mar_1.pdf" },
        { title: "२. माझ्या देशावर माझे प्रेम आहे", pdf: "8mar_2.pdf" },
        { title: "३. लाखाच्या...कोटीच्या गप्पा", pdf: "8mar_3.pdf" },
        { title: "४. नव्या युगाचे गाणे (कविता)", pdf: "8mar_4.pdf" },
        { title: "५. सुरांची जादूगिरी", pdf: "8mar_5.pdf" },
        { title: "६. असा रंगारी श्रावण (कविता)", pdf: "8mar_6.pdf" },
        { title: "७. अण्णा भाऊंची भेट", pdf: "8mar_7.pdf" },
        { title: "८. धाडसी कॅप्टन : राधिका मेनन", pdf: "8mar_8.pdf" },
        { title: "९. विद्याप्रशंसा (कविता)", pdf: "8mar_9.pdf" },
        { title: "१०. लिओनार्दो दा विंची (स्थूलवाचन)", pdf: "8mar_sthul_1.pdf" },
        { title: "११. स्वामी विवेकानंदांची भारतयात्रा", pdf: "8mar_11.pdf" },
        { title: "१२. गोधडी (कविता)", pdf: "8mar_12.pdf" },
        { title: "१३. पाड्यावरचा चहा", pdf: "8mar_13.pdf" },
        { title: "१४. फुलपाखरे", pdf: "8mar_14.pdf" },
        { title: "१५. आळाशी (कविता)", pdf: "8mar_15.pdf" },
        { title: "१६. चोच आणि चारा", pdf: "8mar_16.pdf" },
        { title: "१७. अन्नजाल (कविता)", pdf: "8mar_17.pdf" },
        { title: "१८. जलदिंडी", pdf: "8mar_18.pdf" },
        { title: "१९. गे मायभू (कविता)", pdf: "8mar_19.pdf" },
        { title: "२०. शब्दकोश (स्थूलवाचन)", pdf: "8mar_sthul_2.pdf" },
        { title: "२१. संतवाणी (अ) संत तुकाराम (आ) संत सावता माळी", pdf: "8mar_21.pdf" },
      ],
    },
    {
      name: "2. English",
      chapters: [
        { title: "1.1 Be the Best", pdf: "8eng_1.1.pdf" },
        { title: "1.2 Androcles, and the Lion", pdf: "8eng_1.2.pdf" },
        { title: "1.3 Trees are the Kindest Things I Know", pdf: "8eng_1.3.pdf" },
        { title: "1.4 Miss Slippery", pdf: "8eng_1.4.pdf" },
        { title: "2.1 Try Again", pdf: "8eng_2.1.pdf" },
        { title: "2.2 The House builder", pdf: "8eng_2.2.pdf" },
        { title: "2.3 The Little River", pdf: "8eng_2.3.pdf" },
        { title: "2.4 Excuses ! (A Skit)", pdf: "8eng_2.4.pdf" },
        { title: "2.5 A Heroine of the Sea", pdf: "8eng_2.5.pdf" },
        { title: '3.1 "Why?"', pdf: "8eng_3.1.pdf" },
        { title: "3.2 The Song of Songs", pdf: "8eng_3.2.pdf" },
        { title: "3.3 Truth", pdf: "8eng_3.3.pdf" },
        { title: "3.4 The Two Gentlemen of Verona", pdf: "8eng_3.4.pdf" },
        { title: "4.1 The Vet", pdf: "8eng_4.1.pdf" },
        { title: "4.2 P. V. Sindhu - An Icon of Success", pdf: "8eng_4.2.pdf" },
        { title: "4.3 Golden Chain", pdf: "8eng_4.3.pdf" },
        { title: "4.4 The Unsinkable Ship", pdf: "8eng_4.4.pdf" },
        { title: "4.5 Festivals of North East India", pdf: "8eng_4.5.pdf" },
      ],
    },
    {
      name: "3. Hindi",
      chapters: [
        { title: "१. हे मातृभूमि !", pdf: "8hin_1.1.pdf" },
        { title: "२. वारिस कौन ?", pdf: "8hin_1.2.pdf" },
        { title: "३. नाखून क्यों बढ़ते हैं ?", pdf: "8hin_1.3.pdf" },
        { title: "४. गाँव-शहर", pdf: "8hin_1.4.pdf" },
        { title: "५. मधुबन", pdf: "8hin_1.5.pdf" },
        { title: "६. जरा प्यार से बोलना सीख लीजे", pdf: "8hin_1.6.pdf" },
        { title: "७. मेरे रजा साहब", pdf: "8hin_1.7.pdf" },
        { title: "८. पूर्ण विश्राम", pdf: "8hin_1.8.pdf" },
        { title: "९. अनमोल वाणी", pdf: "8hin_1.9.pdf" },
        { title: "१. धरती का आँगन महके", pdf: "8hin_2.1.pdf" },
        { title: "२. दो लघुकथाएँ", pdf: "8hin_2.2.pdf" },
        { title: "३. लकड़हारा और वन", pdf: "8hin_2.3.pdf" },
        { title: "४. सौहार्द-सौमनस्य", pdf: "8hin_2.4.pdf" },
        { title: "५. खेती से आई तब्दीलियाँ", pdf: "8hin_2.5.pdf" },
        { title: "६. अंधायुग", pdf: "8hin_2.6.pdf" },
        { title: "७. स्वराज्य मेरा जन्मसिद्ध अधिकार है", pdf: "8hin_2.7.pdf" },
        { title: "८. मेरा विद्रोह", pdf: "8hin_2.8.pdf" },
        { title: "९. नहीं कुछ इससे बढ़कर", pdf: "8hin_2.9.pdf" },
      ],
    },
    {
      name: "4. Math",
      chapters: [
        { title: "1. Rational and Irrational numbers", pdf: "8math_1.pdf" },
        { title: "2. Parallel lines and transversals", pdf: "8math_2.pdf" },
        { title: "3. Indices and Cube root", pdf: "8math_3.pdf" },
        { title: "4. Altitudes and Medians of a triangle", pdf: "8math_4.pdf" },
        { title: "5. Expansion formulae", pdf: "8math_5.pdf" },
        { title: "6. Factorisation of Algebraic expressions", pdf: "8math_6.pdf" },
        { title: "7. Variation", pdf: "8math_7.pdf" },
        { title: "8. Quadrilateral : Constructions and Types", pdf: "8math_8.pdf" },
        { title: "9. Discount and Commission", pdf: "8math_9.pdf" },
        { title: "10. Division of Polynomials", pdf: "8math_10.pdf" },
        { title: "11. Statistics", pdf: "8math_11.pdf" },
        { title: "12. Equations in one variable", pdf: "8math_12.pdf" },
        { title: "13. Congruence of triangles", pdf: "8math_13.pdf" },
        { title: "14. Compound interest", pdf: "8math_14.pdf" },
        { title: "15. Area", pdf: "8math_15.pdf" },
        { title: "16. Surface area and Volume", pdf: "8math_16.pdf" },
        { title: "17. Circle : Chord and Arc", pdf: "8math_17.pdf" },
      ],
    },
    {
      name: "5. Science",
      chapters: [
        { title: "1. Living World and Classification of Microbes", pdf: "8sci_1.pdf" },
        { title: "2. Health and Diseases", pdf: "8sci_2.pdf" },
        { title: "3. Force and Pressure", pdf: "8sci_3.pdf" },
        { title: "4. Current Electricity and Magnetism", pdf: "8sci_4.pdf" },
        { title: "5. Inside the Atom", pdf: "8sci_5.pdf" },
        { title: "6. Composition of Matter", pdf: "8sci_6.pdf" },
        { title: "7. Metals and Nonmetals", pdf: "8sci_7.pdf" },
        { title: "8. Pollution", pdf: "8sci_8.pdf" },
        { title: "9. Disaster Management", pdf: "8sci_9.pdf" },
        { title: "10. Cell and Cell Organelles", pdf: "8sci_10.pdf" },
        { title: "11. Human Body and Organ System", pdf: "8sci_11.pdf" },
        { title: "12. Introduction to Acid and Base", pdf: "8sci_12.pdf" },
        { title: "13. Chemical Change and Chemical Bond", pdf: "8sci_13.pdf" },
        { title: "14. Measurement and Effects of Heat", pdf: "8sci_14.pdf" },
        { title: "15. Sound", pdf: "8sci_15.pdf" },
        { title: "16. Reflection of Light", pdf: "8sci_16.pdf" },
        { title: "17. Man made Materials", pdf: "8sci_17.pdf" },
        { title: "18. Ecosystems", pdf: "8sci_18.pdf" },
        { title: "19. Life Cycle of Stars", pdf: "8sci_19.pdf" },
      ],
    },
    {
      name: "6. Itihas",
      chapters: [
        { title: "१. इतिहासाची साधने", pdf: "8h_1.pdf" },
        { title: "२. युरोप आणि भारत", pdf: "8h_2.pdf" },
        { title: "३. ब्रिटिश सत्तेचे परिणाम", pdf: "8h_3.pdf" },
        { title: "४. १८५७ चा स्वातंत्र्यलढा", pdf: "8h_4.pdf" },
        { title: "५. सामाजिक व धार्मिक प्रबोधन", pdf: "8h_5.pdf" },
        { title: "६. स्वातंत्र्य चळवळीच्या युगास प्रारंभ", pdf: "8h_6.pdf" },
        { title: "७. असहकार चळवळ", pdf: "8h_7.pdf" },
        { title: "८. सविनय कायदेभंग चळवळ", pdf: "8h_8.pdf" },
        { title: "९. स्वातंत्र्यलढ्याचे अंतिम पर्व", pdf: "8h_9.pdf" },
        { title: "१०. सशस्त्र क्रांतिकारी चळवळ", pdf: "8h_10.pdf" },
        { title: "११. समतेचा लढा", pdf: "8h_11.pdf" },
        { title: "१२. स्वातंत्र्यप्राप्ती", pdf: "8h_12.pdf" },
        { title: "१३. स्वातंत्र्यलढ्याची परिपूर्ती", pdf: "8h_13.pdf" },
        { title: "१४. महाराष्ट्र राज्याची निर्मिती", pdf: "8h_14.pdf" },
      ],
    },
    {
      name: "7. Bhugol",
      chapters: [
        { title: "१. स्थानिक वेळ व प्रमाण वेळ", pdf: "8bhu_1.pdf" },
        { title: "२. पृथ्वीचे अंतरंग", pdf: "8bhu_2.pdf" },
        { title: "३. आर्द्रता व ढग", pdf: "8bhu_3.pdf" },
        { title: "४. सागरतळरचना", pdf: "8bhu_4.pdf" },
        { title: "५. सागरी प्रवाह", pdf: "8bhu_5.pdf" },
        { title: "६. भूमी उपयोजन", pdf: "8bhu_6.pdf" },
        { title: "७. लोकसंख्या", pdf: "8bhu_7.pdf" },
        { title: "८. उद्योग", pdf: "8bhu_8.pdf" },
        { title: "९. नकाशाप्रमाण", pdf: "8bhu_9.pdf" },
        { title: "१०. क्षेत्रभेट", pdf: "8bhu_10.pdf" },
      ],
    },
    {
      name: "8. Nagarikshastra",
      chapters: [
        { title: "१. संसदीय शासन पद्धतीची ओळख", pdf: "8nag_1.pdf" },
        { title: "२. भारताची संसद", pdf: "8nag_2.pdf" },
        { title: "३. केंद्रीय कार्यकारी मंडळ", pdf: "8nag_3.pdf" },
        { title: "४. भारतातील न्यायव्यवस्था", pdf: "8nag_4.pdf" },
        { title: "५. राज्यशासन", pdf: "8nag_5.pdf" },
        { title: "६. नोकरशाही", pdf: "8nag_6.pdf" },
      ],
    },
  ],

  semiClass9: [
    {
      name: "1. Marathi",
      chapters: [
        { title: "१. वंद्य 'वन्दे मातरम्' (गीत)", pdf: "9mar_1.pdf" },
        { title: "२. संतवाणी (अ) जैसा वृक्ष नेणे- संत नामदेव (आ) धरीला पंढरीचा चोर-संत जनाबाई", pdf: "9mar_2.pdf" },
        { title: "३. कीर्ती कठीयाचा दृष्टान्त", pdf: "9mar_3.pdf" },
        { title: "४. नात्यांची घट्ट वीण", pdf: "9mar_4.pdf" },
        { title: "५. एक होती समई", pdf: "9mar_5.pdf" },
        { title: "हास्यचित्रांतली मुलं (स्थूलवाचन)", pdf: "9mar_sthul_1.pdf" },
        { title: "६. या झोपडीत माझ्या (कविता)", pdf: "9mar_6.pdf" },
        { title: "७. दुपार", pdf: "9mar_7.pdf" },
        { title: "८. अभियंत्यांचे दैवत-डॉ. विश्वेश्वरय्या", pdf: "9mar_8.pdf" },
        { title: "९. मी वाचवतोय (कविता)", pdf: "9mar_9.pdf" },
        { title: "१०. यंत्रांनी केलं बंड", pdf: "9mar_10.pdf" },
        { title: "इंग्लंडचा हिवाळा (स्थूलवाचन)", pdf: "9mar_sthul_2.pdf" },
        { title: "११. मातीची सावली", pdf: "9mar_11.pdf" },
        { title: "१२. महाराष्ट्रावरूनी टाक ओवाळून काया (पोवाडा)", pdf: "9mar_12.pdf" },
        { title: "१३. थोडं 'आ' भारनियमन करूया", pdf: "9mar_13.pdf" },
        { title: "१४. आदर्शवादी मुळगावकर", pdf: "9mar_14.pdf" },
        { title: "१५. निरोप (कविता)", pdf: "9mar_15.pdf" },
        { title: "'बिग ५' च्या सहवासात (स्थूलवाचन)", pdf: "9mar_sthul_3.pdf" },
        { title: "१६. वनवासी (कविता)", pdf: "9mar_16.pdf" },
        { title: "१७. ऑलिंपिक वर्तुळांचा गोफ", pdf: "9mar_17.pdf" },
        { title: "१८. हसरे दुःख", pdf: "9mar_18.pdf" },
        { title: "१९. प्रीतम", pdf: "9mar_19.pdf" },
        { title: "२०. आपुले जगणे...आपुली ओळख!(कविता)", pdf: "9mar_20.pdf" },
        { title: "विश्वकोश (स्थूलवाचन)", pdf: "9mar_sthul_4.pdf" },
      ],
    },
    {
      name: "2. English",
      chapters: [
        { title: "1.1 Walk a little slower ...", pdf: "9eng_1.1.pdf" },
        { title: "1.2 The Fun they Had", pdf: "9eng_1.2.pdf" },
        { title: "1.3 'Hope' is the thing with feathers -", pdf: "9eng_1.3.pdf" },
        { title: "1.4 The Story of Tea", pdf: "9eng_1.4.pdf" },
        { title: "1.5 The Necklace", pdf: "9eng_1.5.pdf" },
        { title: "2.1 Comparisons", pdf: "9eng_2.1.pdf" },
        { title: "2.2 Helen Keller and Anne Sullivan", pdf: "9eng_2.2.pdf" },
        { title: "2.3 Mark Twain", pdf: "9eng_2.3.pdf" },
        { title: "2.4 Please Listen!", pdf: "9eng_2.4.pdf" },
        { title: "2.5 A Play", pdf: "9eng_2.5.pdf" },
        { title: "3.1 Coromandel Fishers", pdf: "9eng_3.1.pdf" },
        { title: "3.2 The Fall of Troy", pdf: "9eng_3.2.pdf" },
        { title: "3.3 To a Butterfly", pdf: "9eng_3.3.pdf" },
        { title: "3.4 Think Before You Speak!", pdf: "9eng_3.4.pdf" },
        { title: "3.5 Great Scientists", pdf: "9eng_3.5.pdf" },
        { title: "4.1 What is Success?", pdf: "9eng_4.1.pdf" },
        { title: "4.2 Reading Works of Art", pdf: "9eng_4.2.pdf" },
        { title: "4.3 Silver", pdf: "9eng_4.3.pdf" },
        { title: "4.4 The Tempest", pdf: "9eng_4.4.pdf" },
        { title: "4.5 The Last Lesson", pdf: "9eng_4.5.pdf" },
      ],
    },
    {
      name: "3. Hindi",
      chapters: [
        { title: "१. चाँदनी रात", pdf: "9hin_1.1.pdf" },
        { title: "२. बिल्ली का बिलुंगड़ा", pdf: "9hin_1.2.pdf" },
        { title: "३. कबीर (पूरक पठन)", pdf: "9hin_1.3.pdf" },
        { title: "४. किताबें", pdf: "9hin_1.4.pdf" },
        { title: "५. जूलिया", pdf: "9hin_1.5.pdf" },
        { title: "६. ऐ सखि ! (पूरक पठन)", pdf: "9hin_1.6.pdf" },
        { title: "७. डॉक्टर का अपहरण", pdf: "9hin_1.7.pdf" },
        { title: "८. वीरभूमि पर कुछ दिन", pdf: "9hin_1.8.pdf" },
        { title: "९. वरदान माँगूँगा नहीं", pdf: "9hin_1.9.pdf" },
        { title: "१०. रात का चौकीदार (पूरक पठन)", pdf: "9hin_1.10.pdf" },
        { title: "११. निर्माणों के पावन युग में", pdf: "9hin_1.11.pdf" },
        { title: "१. कह कविराय", pdf: "9hin_2.1.pdf" },
        { title: "२. जंगल (पूरक पठन)", pdf: "9hin_2.2.pdf" },
        { title: "३. इनाम", pdf: "9hin_2.3.pdf" },
        { title: "४. सिंधु का जल", pdf: "9hin_2.4.pdf" },
        { title: "५. अतीत के पत्र", pdf: "9hin_2.5.pdf" },
        { title: "६. निसर्ग वैभव (पूरक पठन)", pdf: "9hin_2.6.pdf" },
        { title: "७. शिष्टाचार", pdf: "9hin_2.7.pdf" },
        { title: "८. उड़ान", pdf: "9hin_2.8.pdf" },
        { title: "९. मेरे पिता जी (पूरक पठन)", pdf: "9hin_2.9.pdf" },
        { title: "१०. अपराजेय", pdf: "9hin_2.10.pdf" },
        { title: "११. स्वतंत्रता गान", pdf: "9hin_2.11.pdf" },
      ],
    },
    {
      name: "4. Math Part-1",
      chapters: [
        { title: "1. Sets", pdf: "9alg_1.pdf" },
        { title: "2. Real Numbers", pdf: "9alg_2.pdf" },
        { title: "3. Polynomials", pdf: "9alg_3.pdf" },
        { title: "4. Ratio and Proportion", pdf: "9alg_4.pdf" },
        { title: "5. Linear Equations in Two Variables", pdf: "9alg_5.pdf" },
        { title: "6. Financial Planning", pdf: "9alg_6.pdf" },
        { title: "7. Statistics", pdf: "9alg_7.pdf" },
      ],
    },
    {
      name: "5. Math Part-2",
      chapters: [
        { title: "1. Basic Concepts in Geometry", pdf: "9geo_1.pdf" },
        { title: "2. Parallel Lines", pdf: "9geo_2.pdf" },
        { title: "3. Triangles", pdf: "9geo_3.pdf" },
        { title: "4. Constructions of Triangles", pdf: "9geo_4.pdf" },
        { title: "5. Quadrilaterals", pdf: "9geo_5.pdf" },
        { title: "6. Circle", pdf: "9geo_6.pdf" },
        { title: "7. Co-ordinate Geometry", pdf: "9geo_7.pdf" },
        { title: "8. Trigonometry", pdf: "9geo_8.pdf" },
        { title: "9. Surface Area and Volume", pdf: "9geo_9.pdf" },
      ],
    },
    {
      name: "6. Science",
      chapters: [
        { title: "1. Laws of Motion", pdf: "9sci_1.pdf" },
        { title: "2. Work and Energy", pdf: "9sci_2.pdf" },
        { title: "3. Current Electricity", pdf: "9sci_3.pdf" },
        { title: "4. Measurement of Matter", pdf: "9sci_4.pdf" },
        { title: "5. Acids, Bases and Salts", pdf: "9sci_5.pdf" },
        { title: "6. Classification of Plants", pdf: "9sci_6.pdf" },
        { title: "7. Energy Flow in an Ecosystem", pdf: "9sci_7.pdf" },
        { title: "8. Useful and Harmful Microbes", pdf: "9sci_8.pdf" },
        { title: "9. Environmental Management", pdf: "9sci_9.pdf" },
        { title: "10. Information Communication Technology (ICT)", pdf: "9sci_10.pdf" },
        { title: "11. Reflection of Light", pdf: "9sci_11.pdf" },
        { title: "12. Study of Sound", pdf: "9sci_12.pdf" },
        { title: "13. Carbon : An important element", pdf: "9sci_13.pdf" },
        { title: "14. Substances in Common Use", pdf: "9sci_14.pdf" },
        { title: "15. Life Processes in Living Organisms", pdf: "9sci_15.pdf" },
        { title: "16. Heredity and Variation", pdf: "9sci_16.pdf" },
        { title: "17. Introduction to Biotechnology", pdf: "9sci_17.pdf" },
        { title: "18. Observing Space : Telescopes", pdf: "9sci_18.pdf" },
      ],
    },
    {
      name: "7. Itihas",
      chapters: [
        { title: "१. इतिहासाची साधने", pdf: "9h_1.pdf" },
        { title: "२. भारत : १९६० नंतरच्या घडामोडी", pdf: "9h_2.pdf" },
        { title: "३. भारतापुढील अंतर्गत आव्हाने", pdf: "9h_3.pdf" },
        { title: "४. आर्थिक विकास", pdf: "9h_4.pdf" },
        { title: "५. शैक्षणिक वाटचाल", pdf: "9h_5.pdf" },
        { title: "६. महिला व अन्य दुर्बल घटकांचे सक्षमीकरण", pdf: "9h_6.pdf" },
        { title: "७. विज्ञान व तंत्रज्ञान", pdf: "9h_7.pdf" },
        { title: "८. उद्योग व व्यापार", pdf: "9h_8.pdf" },
        { title: "९. बदलते जीवन : भाग १", pdf: "9h_9.pdf" },
        { title: "१०. बदलते जीवन : भाग २", pdf: "9h_10.pdf" },
      ],
    },
    {
      name: "8. Bhugol",
      chapters: [
        { title: "१. वितरणाचे नकाशे", pdf: "9bhu_1.pdf" },
        { title: "२. अंतर्गत हालचाली", pdf: "9bhu_2.pdf" },
        { title: "३. बाह्यप्रक्रिया भाग-१", pdf: "9bhu_3.pdf" },
        { title: "४. बाह्यप्रक्रिया भाग-२", pdf: "9bhu_4.pdf" },
        { title: "५. वृष्टी", pdf: "9bhu_5.pdf" },
        { title: "६. सागरजलाचे गुणधर्म", pdf: "9bhu_6.pdf" },
        { title: "७. आंतरराष्ट्रीय वाररेषा", pdf: "9bhu_7.pdf" },
        { title: "८. अर्थशास्त्राशी परिचय", pdf: "9bhu_8.pdf" },
        { title: "९. व्यापार", pdf: "9bhu_9.pdf" },
        { title: "१०. नागरीकरण", pdf: "9bhu_10.pdf" },
        { title: "११. वाहतूक व संदेशवहन", pdf: "9bhu_11.pdf" },
        { title: "१२. पर्यटन", pdf: "9bhu_12.pdf" },
      ],
    },
    {
      name: "9. Rajyashastra",
      chapters: [
        { title: "१. महायुद्धोत्तर राजकीय घडामोडी", pdf: "9raj_1.pdf" },
        { title: "२. भारताच्या परराष्ट्र धोरणाची वाटचाल", pdf: "9raj_2.pdf" },
        { title: "३. भारताची सुरक्षा व्यवस्था", pdf: "9raj_3.pdf" },
        { title: "४. संयुक्त राष्ट्रे", pdf: "9raj_4.pdf" },
        { title: "५. भारत व अन्य देश", pdf: "9raj_5.pdf" },
        { title: "६. आंतरराष्ट्रीय समस्या", pdf: "9raj_6.pdf" },
      ],
    },
  ],

  semiClass10: [
    {
      name: "1. Marathi",
      chapters: [
        { title: "१. जय जय हे भारत देशा (गीत)", pdf: "10mar_1.pdf" },
        { title: "२. बोलतो मराठी...", pdf: "10mar_2.pdf" },
        { title: "३. आजी : कुटुंबाचं आगळ", pdf: "10mar_3.pdf" },
        { title: "४. उत्तमलक्षण (संतकाव्य)", pdf: "10mar_4.pdf" },
        { title: "५. वसंतहृदय चैत्र", pdf: "10mar_5.pdf" },
        { title: "बालसाहित्यिका : गिरिजा कीर (स्थूलवाचन)", pdf: "10mar_sthul_1.pdf" },
        { title: "६. वस्तू (कविता)", pdf: "10mar_6.pdf" },
        { title: "७. गवताचे पाते", pdf: "10mar_7.pdf" },
        { title: "८. वाट पाहताना", pdf: "10mar_8.pdf" },
        { title: "९. आश्वासक चित्र (कविता)", pdf: "10mar_9.pdf" },
        { title: "१०. आप्पांचे पत्र", pdf: "10mar_10.pdf" },
        { title: "मनक्या पेरेन लागा (स्थूलवाचन)", pdf: "10mar_sthul_2.pdf" },
        { title: "११. गोष्ट अरुणिमाची", pdf: "10mar_11.pdf" },
        { title: "१२. भरतवाक्य (कविता)", pdf: "10mar_12.pdf" },
        { title: "१३. कर्ते सुधारक कर्वे", pdf: "10mar_13.pdf" },
        { title: "१४. काळे केस", pdf: "10mar_14.pdf" },
        { title: "१५. खोद आणखी थोडेसे (कविता)", pdf: "10mar_15.pdf" },
        { title: "वीरांगना (स्थूलवाचन)", pdf: "10mar_sthul_3.pdf" },
        { title: "१६. आकाशी झेप घे रे (कविता)", pdf: "10mar_16.pdf" },
        { title: "१७. सोनाली", pdf: "10mar_17.pdf" },
        { title: "१८. निर्णय", pdf: "10mar_18.pdf" },
        { title: "१९. तू झालास मूक समाजाचा नायक (कविता)", pdf: "10mar_19.pdf" },
        { title: "२०. सर्व विश्वचि व्हावे सुखी", pdf: "10mar_20.pdf" },
        { title: "व्युत्पत्ती कोश (स्थूलवाचन)", pdf: "10mar_sthul_4.pdf" },
      ],
    },
    {
      name: "2. English",
      chapters: [
        { title: "1.1 A Teenager's Prayer", pdf: "10eng_1.1.pdf" },
        { title: "1.2 An Encounter of a Special Kind", pdf: "10eng_1.2.pdf" },
        { title: "1.3 Basketful of Moonlight", pdf: "10eng_1.3.pdf" },
        { title: "1.4 Be SMART...!", pdf: "10eng_1.4.pdf" },
        { title: "1.5 His First Flight", pdf: "10eng_1.5.pdf" },
        { title: "2.1 You Start Dying Slowly ...", pdf: "10eng_2.1.pdf" },
        { title: "2.2 The Boy who Broke The Bank", pdf: "10eng_2.2.pdf" },
        { title: "2.3 The Twins", pdf: "10eng_2.3.pdf" },
        { title: "2.4 An Epitome of Courage", pdf: "10eng_2.4.pdf" },
        { title: "2.5 Book Review - Swami and Friends", pdf: "10eng_2.5.pdf" },
        { title: "2.6 World Heritage", pdf: "10eng_2.6.pdf" },
        { title: "3.1 If ...", pdf: "10eng_3.1.pdf" },
        { title: "3.2 A Lesson in Life from a Beggar", pdf: "10eng_3.2.pdf" },
        { title: "3.3 Stopping by Woods on a Snowy Evening", pdf: "10eng_3.3.pdf" },
        { title: "3.4 Let's March!", pdf: "10eng_3.4.pdf" },
        { title: "3.5 The Alchemy of Nature", pdf: "10eng_3.5.pdf" },
        { title: "4.1 The World is Mine", pdf: "10eng_4.1.pdf" },
        { title: "4.2 Bholi", pdf: "10eng_4.2.pdf" },
        { title: "4.3 O Captain! My Captain!", pdf: "10eng_4.3.pdf" },
        { title: "4.4 Unbeatable Super Mom - Mary Kom", pdf: "10eng_4.4.pdf" },
        { title: "4.5 Joan of Arc", pdf: "10eng_4.5.pdf" },
        { title: "4.6 A Brave Heart Dedicated to Science and Humanity", pdf: "10eng_4.6.pdf" },
      ],
    },
    {
      name: "3. Hindi",
      chapters: [
        { title: "१. भारत महिमा", pdf: "10hin_1.1.pdf" },
        { title: "२. लक्ष्मी", pdf: "10hin_1.2.pdf" },
        { title: "३. वाह रे ! हमदर्द", pdf: "10hin_1.3.pdf" },
        { title: "४. मन (पूरक पठन)", pdf: "10hin_1.4.pdf" },
        { title: "५. गोवा : जैसा मैंने देखा", pdf: "10hin_1.5.pdf" },
        { title: "६. गिरिधर नागर", pdf: "10hin_1.6.pdf" },
        { title: "७. खुला आकाश (पूरक पठन)", pdf: "10hin_1.7.pdf" },
        { title: "८. गजल", pdf: "10hin_1.8.pdf" },
        { title: "९. रीढ़ की हड्डी", pdf: "10hin_1.9.pdf" },
        { title: "१०. ठेस (पूरक पठन)", pdf: "10hin_1.10.pdf" },
        { title: "११. कृषक का गान", pdf: "10hin_1.11.pdf" },
        { title: "१. बरषहिं जलद", pdf: "10hin_2.1.pdf" },
        { title: "२. दो लघुकथाएँ (पूरक पठन)", pdf: "10hin_2.2.pdf" },
        { title: "३. श्रम साधना", pdf: "10hin_2.3.pdf" },
        { title: "४. छापा", pdf: "10hin_2.4.pdf" },
        { title: "५. ईमानदारी की प्रतिमूर्ति", pdf: "10hin_2.5.pdf" },
        { title: "६. हम इस धरती की संतति हैं (पूरक पठन)", pdf: "10hin_2.6.pdf" },
        { title: "७. महिला आश्रम", pdf: "10hin_2.7.pdf" },
        { title: "८. अपनी गंध नहीं बेचूँगा", pdf: "10hin_2.8.pdf" },
        { title: "९. जब तक जिंदा रहूँ, लिखता रहूँ", pdf: "10hin_2.9.pdf" },
        { title: "१०. बूढ़ी काकी (पूरक पठन)", pdf: "10hin_2.10.pdf" },
        { title: "११. समता की ओर", pdf: "10hin_2.11.pdf" },
      ],
    },
    {
      name: "4. Math Part-1",
      chapters: [
        { title: "1. Linear Equations in Two Variables", pdf: "10alg_1.pdf" },
        { title: "2. Quadratic Equations", pdf: "10alg_2.pdf" },
        { title: "3. Arithmetic Progression", pdf: "10alg_3.pdf" },
        { title: "4. Financial Planning", pdf: "10alg_4.pdf" },
        { title: "5. Probability", pdf: "10alg_5.pdf" },
        { title: "6. Statistics", pdf: "10alg_6.pdf" },
      ],
    },
    {
      name: "5. Math Part-2",
      chapters: [
        { title: "1. Similarity", pdf: "10geo_1.pdf" },
        { title: "2. Pythagoras Theorem", pdf: "10geo_2.pdf" },
        { title: "3. Circle", pdf: "10geo_3.pdf" },
        { title: "4. Geometric Constructions", pdf: "10geo_4.pdf" },
        { title: "5. Co-ordinate Geometry", pdf: "10geo_5.pdf" },
        { title: "6. Trigonometry", pdf: "10geo_6.pdf" },
        { title: "7. Mensuration", pdf: "10geo_7.pdf" },
      ],
    },
    {
      name: "6. Science Part-1",
      chapters: [
        { title: "1. Gravitation", pdf: "10s1_1.pdf" },
        { title: "2. Periodic Classification of Element", pdf: "10s1_2.pdf" },
        { title: "3. Chemical reactions and equations", pdf: "10s1_3.pdf" },
        { title: "4. Effects of electric current", pdf: "10s1_4.pdf" },
        { title: "5. Heat", pdf: "10s1_5.pdf" },
        { title: "6. Refraction of light", pdf: "10s1_6.pdf" },
        { title: "7. Lenses", pdf: "10s1_7.pdf" },
        { title: "8. Metallurgy", pdf: "10s1_8.pdf" },
        { title: "9. Carbon compounds", pdf: "10s1_9.pdf" },
        { title: "10. Space Missions", pdf: "10s1_10.pdf" },
      ],
    },
    {
      name: "7. Science Part-2",
      chapters: [
        { title: "1. Heredity and Evolution", pdf: "10s2_1.pdf" },
        { title: "2. Life Processes in Living Organisms Part -1", pdf: "10s2_2.pdf" },
        { title: "3. Life Processes in Living Organisms Part - 2", pdf: "10s2_3.pdf" },
        { title: "4. Environmental management", pdf: "10s2_4.pdf" },
        { title: "5. Towards Green Energy", pdf: "10s2_5.pdf" },
        { title: "6. Animal Classification", pdf: "10s2_6.pdf" },
        { title: "7. Introduction to Microbiology", pdf: "10s2_7.pdf" },
        { title: "8. Cell Biology and Biotechnology", pdf: "10s2_8.pdf" },
        { title: "9. Social health", pdf: "10s2_9.pdf" },
        { title: "10. Disaster Management", pdf: "10s2_10.pdf" },
      ],
    },
    {
      name: "8. Itihas",
      chapters: [
        { title: "१. इतिहासलेखन : पाश्चात्त्य परंपरा", pdf: "10h_1.pdf" },
        { title: "२. इतिहासलेखन : भारतीय परंपरा", pdf: "10h_2.pdf" },
        { title: "३. उपयोजित इतिहास", pdf: "10h_3.pdf" },
        { title: "४. भारतीय कलांचा इतिहास", pdf: "10h_4.pdf" },
        { title: "५. प्रसारमाध्यमे आणि इतिहास", pdf: "10h_5.pdf" },
        { title: "६. मनोरंजनाची माध्यमे आणि इतिहास", pdf: "10h_6.pdf" },
        { title: "७. खेळ आणि इतिहास", pdf: "10h_7.pdf" },
        { title: "८. पर्यटन आणि इतिहास", pdf: "10h_8.pdf" },
        { title: "९. ऐतिहासिक ठेव्यांचे जतन", pdf: "10h_9.pdf" },
      ],
    },
    {
      name: "9. Bhugol",
      chapters: [
        { title: "१. क्षेत्रभेट", pdf: "10bhu_1.pdf" },
        { title: "२. स्थान-विस्तार", pdf: "10bhu_2.pdf" },
        { title: "३. प्राकृतिक रचना व जलप्रणाली", pdf: "10bhu_3.pdf" },
        { title: "४. हवामान", pdf: "10bhu_4.pdf" },
        { title: "५. नैसर्गिक वनस्पती व प्राणी", pdf: "10bhu_5.pdf" },
        { title: "६. लोकसंख्या", pdf: "10bhu_6.pdf" },
        { title: "७. मानवी वस्ती", pdf: "10bhu_7.pdf" },
        { title: "८. अर्थव्यवस्था आणि व्यवसाय", pdf: "10bhu_8.pdf" },
        { title: "९. पर्यटन, वाहतूक आणि संदेशवहन", pdf: "10bhu_9.pdf" },
      ],
    },
    {
      name: "10. Rajyashastra",
      chapters: [
        { title: "१. संविधानाची वाटचाल", pdf: "10raj_1.pdf" },
        { title: "२. निवडणूक प्रक्रिया", pdf: "10raj_2.pdf" },
        { title: "३. राजकीय पक्ष", pdf: "10raj_3.pdf" },
        { title: "४. सामाजिक व राजकीय चळवळी", pdf: "10raj_4.pdf" },
        { title: "५. भारतीय लोकशाहीसमोरील आव्हाने", pdf: "10raj_5.pdf" },
      ],
    },
  ],
};

const PALETTE = ['#356DF3', '#5A8CFF', '#16A477', '#6366F1', '#8B5CF6', '#10B981', '#E9A23B', '#EC4899', '#0EA5E9', '#F97316'];

export async function seedDatabase(): Promise<void> {
  await initializeDatabase();

  const existingProfile = db.prepare('SELECT id FROM student_profile WHERE id = 1').get();
  if (!existingProfile) {
    db.prepare(`
      INSERT INTO student_profile (
        id, name, class_name, board, medium, school_name,
        school_start_time, school_end_time, academic_year,
        target_percentage, target_marks, exam_date, daily_study_hours
      ) VALUES (1, ?, 'semiClass10', 'Maharashtra State Board (SSC)', 'Marathi / Semi-English',
        'Dr. Radhakrishnan Vidyalaya, Sawalapur', '10:30', '17:30', '2026-2027',
        95.0, 475, ?, 4.5)
    `).run(process.env.STUDENT_NAME || 'Naitik Shyam Bobade', process.env.BOARD_EXAM_DATE || '2027-02-15T11:00:00');
  }

  const existingStreak = db.prepare('SELECT id FROM streaks WHERE id = 1').get();
  if (!existingStreak) {
    const today = new Date().toISOString().split('T')[0];
    db.prepare('INSERT INTO streaks (id, current_streak, longest_streak, total_active_days, last_completed_date) VALUES (1, 1, 1, 1, ?)').run(today);
  }

  const subjectCount = db.prepare('SELECT COUNT(*) as c FROM subjects').get() as { c: number };
  if (!subjectCount || subjectCount.c === 0) {
    for (const [classLevel, subjects] of Object.entries(SYLLABUS_BY_CLASS)) {
      subjects.forEach((subj, sIdx) => {
        const code = `${classLevel}_${sIdx + 1}`;
        const color = PALETTE[sIdx % PALETTE.length];
        const res = db.prepare(`
          INSERT INTO subjects (class_level, code, name, category, icon, color, total_marks, board_paper_marks, internal_marks, display_order)
          VALUES (?, ?, ?, 'SSC', 'BookOpen', ?, 100, 80, 20, ?)
        `).run(classLevel, code, subj.name, color, sIdx + 1);

        const subjectId = res.lastInsertRowid;
        subj.chapters.forEach((ch, cIdx) => {
          const isFirst = classLevel === 'semiClass10' && cIdx === 0;
          const isSecond = classLevel === 'semiClass10' && cIdx === 1;
          const status = isFirst ? 'Fully Completed' : isSecond ? 'Learning' : 'Not Started';
          const pct = isFirst ? 100 : isSecond ? 40 : 0;
          const today = new Date().toISOString().split('T')[0];
          const nextRev = new Date(Date.now() + (cIdx + 1) * 86400000 * 2).toISOString().split('T')[0];

          const chInsert = db.prepare(`
            INSERT INTO chapters (
              subject_id, class_level, chapter_number, title, pdf_filename,
              status, completion_percentage, confidence_level, last_studied_date, next_revision_date, summary_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
          `).run(
            subjectId,
            classLevel,
            cIdx + 1,
            ch.title,
            ch.pdf,
            status,
            pct,
            isFirst ? 4 : 3,
            isFirst || isSecond ? today : null,
            nextRev,
            `Official Textbook PDF: ${ch.pdf} | ${subj.name} — ${ch.title}`
          );

          if (classLevel === 'semiClass10' && cIdx < 2) {
            db.prepare(`
              INSERT INTO revision_schedule (
                subject_id, subject_name, chapter_id, chapter_name,
                last_studied_date, next_revision_date, importance, confidence_level,
                key_formulas_json, flashcards_json, status
              ) VALUES (?, ?, ?, ?, ?, ?, 'High', ?, ?, ?, 'Scheduled')
            `).run(
              subjectId,
              subj.name,
              chInsert.lastInsertRowid,
              ch.title,
              today,
              nextRev,
              isFirst ? 4 : 3,
              JSON.stringify([`Chapter PDF: ${ch.pdf}`, `Core Topic: ${ch.title}`]),
              JSON.stringify([{ front: ch.title, back: `Refer to ${ch.pdf} (${subj.name})` }])
            );
          }
        });
      });
    }
  }

  const achCount = db.prepare('SELECT COUNT(*) as c FROM achievements').get() as { c: number };
  if (!achCount || achCount.c === 0) {
    const badges = [
      ['FIRST_MISSION', 'First Mission Completed', 'Complete your first AI Daily Mission.', 'Missions', 'Rocket', 100, 'Complete 1 Daily Mission'],
      ['STREAK_3', '3-Day Streak', 'Maintain a 3-day consecutive study streak.', 'Consistency', 'Flame', 150, 'Reach a 3-Day Streak'],
      ['STREAK_7', '7-Day Consistency', 'Maintain a 7-day study streak.', 'Consistency', 'Zap', 300, 'Reach a 7-Day Streak'],
      ['PERFECT_HW_WEEK', 'Perfect Homework Week', 'Verify 7 handwritten homework submissions.', 'Homework', 'CheckCircle2', 400, 'Verify 7 Homework Submissions'],
      ['MATH_MASTER', 'Mathematics Master', 'Complete 50% of 4. Math Part-1 and 5. Math Part-2.', 'Subjects', 'Calculator', 500, '50% Math Syllabus Completed'],
      ['SCIENCE_SPECIALIST', 'Science Specialist', 'Complete 50% of 6. Science Part-1 and 7. Science Part-2.', 'Subjects', 'Atom', 500, '50% Science Syllabus Completed'],
      ['REVISION_CHAMPION', 'Revision Champion', 'Complete 10 spaced-repetition revisions.', 'Revision', 'RefreshCw', 350, 'Complete 10 Revisions'],
      ['WEEKLY_WINNER', 'Weekly Test Winner', 'Score 80% or higher in a Weekly Examination.', 'Examinations', 'Trophy', 450, 'Score >= 80% in Weekly Exam'],
      ['STREAK_30', '30-Day Streak', 'Maintain daily consistency for 30 days.', 'Milestones', 'Crown', 1000, 'Reach a 30-Day Streak'],
      ['FULL_SYLLABUS', 'Full Syllabus Completed', 'Reach 100% completion in semiClass10.', 'Milestones', 'Award', 2500, '100% Syllabus Completion'],
    ];
    for (const b of badges) {
      db.prepare(`
        INSERT INTO achievements (code, title, description, category, icon, xp_reward, condition_text, is_unlocked)
        VALUES (?, ?, ?, ?, ?, ?, ?, 0)
      `).run(...b);
    }
  }

  const defaultSettings: Record<string, string> = {
    theme: 'light',
    active_class: process.env.ACTIVE_CLASS || 'semiClass10',
    gemini_model: process.env.GEMINI_MODEL || 'gemini-2.5-flash',
    homework_deadline: process.env.DAILY_HOMEWORK_DEADLINE || '22:45',
    weekly_test_day: 'Sunday',
    browser_notifications: 'true',
    auto_backup: 'true',
  };
  for (const [k, v] of Object.entries(defaultSettings)) {
    const ex = db.prepare('SELECT setting_key FROM application_settings WHERE setting_key = ?').get(k);
    if (!ex) db.prepare('INSERT INTO application_settings (setting_key, setting_value) VALUES (?, ?)').run(k, v);
  }
}
