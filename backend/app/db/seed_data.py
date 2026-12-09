"""Dữ liệu khởi tạo (seed) chuyên sâu cho cơ sở dữ liệu bệnh hại lúa RiceSense."""

DISCLAIMER = ('Thông tin chỉ mang tính tham khảo. Tên thuốc, liều lượng và thời điểm phun cần theo hướng dẫn '
 'của cán bộ bảo vệ thực vật địa phương và nhãn thuốc đang được phép lưu hành.')

INITIAL_DISEASES = [{'key': 'Blast',
  'slug': 'blast',
  'icon': '🔥',
  'name_vi': 'Bệnh đạo ôn',
  'scientific': 'Pyricularia oryzae (Magnaporthe oryzae) (nấm)',
  'summary': 'Một trong những bệnh nguy hiểm nhất trên lúa. Bệnh có thể xuất hiện trên lá, đốt '
             'thân và cổ bông; đạo ôn cổ bông gây lép lửng nặng.',
  'short_cause': 'Nấm Pyricularia oryzae (Magnaporthe oryzae)',
  'short_symptoms': 'Vết bệnh hình thoi hoặc mắt én, tâm màu xám trắng, viền ngoài màu nâu đậm '
                    'hoặc đỏ nâu.',
  'short_treatment': 'Giữ đủ nước trên ruộng, ngưng bón đạm, phun thuốc hoạt chất Tricyclazole, '
                     'Isoprothiolane, Fenoxanil.',
  'show_on_home': True,
  'display_order': 1,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Nấm Pyricularia oryzae. Bào tử phát tán theo gió và nảy mầm khi lá ướt kéo '
                      'dài (sương, mưa phùn), nhiệt độ mát. Nấm tồn tại trên rơm rạ, hạt giống và '
                      'cỏ dại.'},
             {'title': 'Các dạng bệnh',
              'text': 'Đạo ôn lá (giai đoạn mạ đến đẻ nhánh), đạo ôn đốt thân và đạo ôn cổ bông – '
                      'cổ gié (giai đoạn trổ). Dạng cổ bông thường gây thiệt hại nặng nhất vì làm '
                      'hạt lép hàng loạt.'},
             {'title': 'Dễ nhầm với',
              'text': 'Bệnh đốm nâu có đốm tròn hoặc bầu dục, thường không có tâm xám trắng rõ '
                      'dạng mắt én. Bệnh khô vằn có vết loang vằn vện ở bẹ lá, không có vết hình '
                      'thoi.'},
             {'title': 'Lưu ý quản lý',
              'text': 'Giống kháng có thể mất tính kháng khi nòi nấm thay đổi. Nên theo dõi thông '
                      'báo dự báo sâu bệnh của cơ quan bảo vệ thực vật địa phương để phòng đúng '
                      'lúc.'},
             {'title': 'Chu trình sinh học & Tốc độ bùng phát',
              'text': 'Trong điều kiện ẩm độ trên 93% và có màng nước sương đọng trên lá liên tục '
                      '6–8 giờ, bào tử nấm nảy mầm xuyên thẳng qua lớp biểu bì lá. Chỉ sau 4–5 '
                      'ngày, một vết bệnh mới đã sinh ra hàng nghìn bào tử thứ cấp phát tán theo '
                      'gió gây cháy sụp ("lụi ổ") rất nhanh.'},
             {'title': 'Cơ chế giảm sức đề kháng do khô nước & dư đạm',
              'text': 'Bón thừa đạm làm hàm lượng đạm hòa tan tự do trong mô lá tăng cao, vách tế '
                      'bào mỏng đi. Đồng thời, nếu tháo cạn nước ruộng lúc đang bị đạo ôn, rễ lúa '
                      'không hút được Silic hòa tan làm giảm mạnh khả năng chống chịu tự nhiên của '
                      'cây.'}],
  'causes': ['Do nấm Pyricularia oryzae (Magnaporthe oryzae) gây ra.',
             'Bào tử nấm phát tán mạnh theo gió, bám lên bề mặt lá và nảy mầm khi có màng nước '
             'hoặc sương đọng kéo dài.',
             'Nguồn nấm lưu tồn trên rơm rạ, hạt giống nhiễm bệnh, lúa chét và các loài cỏ dại '
             'quanh ruộng.',
             'Bón thừa đạm, thiếu kali/silic làm vách tế bào biểu bì lá mỏng, khiến nấm dễ dàng '
             'xuyên qua.'],
  'symptoms': ['Trên lá: vết hình thoi hoặc mắt én, tâm xám trắng, viền nâu đậm.',
               'Vết bệnh nhiều và liên kết làm lá khô cháy (cháy lá).',
               'Đạo ôn cổ bông: cổ bông thâm nâu, héo, bông dễ gãy, hạt lép.',
               'Có thể bị ở đốt thân, làm thân gãy gục.',
               'Giai đoạn khởi phát (vết cấp 1): Chấm nhỏ bằng đầu kim màu xanh xám nhạt hơi ướt, '
               'sau chuyển nâu.',
               'Giai đoạn điển hình (vết cấp 3–5): Phình rộng ở giữa, nhọn hai đầu tạo hình thoi '
               '(mắt én), tâm xám tro chứa lớp mốc bào tử mặt dưới lá, rìa nâu đỏ sẫm.'],
  'conditions': ['Đêm lạnh, sáng có sương mù, ẩm độ cao, trời âm u ít nắng.',
                 'Bón thừa hoặc bón muộn đạm; ruộng thiếu nước, đất cát.',
                 'Giống nhiễm, gieo sạ quá dày.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Chọn giống kháng; xử lý hạt giống; không gieo mạ quá dày.',
                          'Không bón thừa đạm cho mạ.'],
              'treat': ['Nếu thấy vết bệnh trên mạ, phun thuốc đặc trị đạo ôn trước khi cấy theo '
                        'khuyến cáo.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Bón cân đối, tăng kali, hạn chế dư đạm.',
                          'Giữ nước đều ruộng, tránh để ruộng khô.'],
              'treat': ['Khi thấy vết bệnh trên lá: ngưng bón đạm, giữ đủ nước và phun thuốc đạo '
                        'ôn theo hướng dẫn, nhất là khi thời tiết sương mù, ẩm.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Đây là thời điểm quan trọng để phòng đạo ôn cổ bông: theo dõi sát thời '
                          'tiết và tình hình ruộng.',
                          'Cân nhắc phun phòng trước và trong giai đoạn trổ (khi bắt đầu trổ rải '
                          'rác) ở ruộng có nguy cơ cao.'],
              'treat': ['Phun thuốc đặc trị đạo ôn đúng thời điểm theo hướng dẫn của cán bộ BVTV; '
                        'phun lại nếu thời tiết thuận lợi cho bệnh.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Thu gom, xử lý rơm rạ nhiễm bệnh; không để rơm mang bệnh làm nguồn lây '
                          'vụ sau.'],
              'treat': ['Phun thuốc ở giai đoạn này ít hiệu quả; thu hoạch kịp thời để giảm thiệt '
                        'hại.']}],
  'images': [{'src': '/diseases/blast/dao-on-la-1.jpg',
              'caption': 'Vết đạo ôn hình mắt én trên lá'},
             {'src': '/diseases/blast/dao-on-la-2.webp', 'caption': 'Đạo ôn trên lá lúa'},
             {'src': '/diseases/blast/dao-on-co-bong-1.jpg', 'caption': 'Đạo ôn cổ bông'},
             {'src': '/diseases/blast/blast-demo-1.jpg',
              'caption': 'Đạo ôn cổ gié làm hạt trên bông thâm nâu và lép khô (cạnh bông lúa khỏe)'},
             {'src': '/diseases/blast/blast-demo-2.jpg',
              'caption': 'Các nhánh gié trên bông lúa bị đạo ôn tấn công gây hạt lép nâu xám'},
             {'src': '/diseases/blast/blast-demo-3.jpg',
              'caption': 'Toàn bộ bông lúa bị khô lép trắng hoàn toàn do đạo ôn cổ bông nặng'}],
  'meta': {'pathogen_type': 'Nấm túi (Ascomycota)',
           'severity': 'Rất cao (Bệnh hại số 1 trên lúa)',
           'severity_tone': 'danger',
           'yield_loss': '20% – 80% (có thể mất trắng nếu gãy cổ bông hàng loạt)',
           'affected_parts': 'Phiến lá, cổ lá, đốt thân, cổ bông, cổ gié và hạt lúa',
           'peak_stage': 'Đẻ nhánh rộ (25–40 NSS) & Trước – sau trổ bông',
           'transmission': 'Bào tử phát tán xa theo gió, mưa phùn; lưu tồn trong rơm rạ & hạt '
                           'giống',
           'weather_trigger': 'Nhiệt độ 20–28°C, ẩm độ > 90%, đêm lạnh sáng sương mù dày, trời âm '
                              'u ít nắng',
           'economic_threshold': 'Kiểm tra kỹ nơi lúa xanh đậm (lối đi, góc ruộng): xử lý ngay khi '
                                 'tỷ lệ lá có vết cấp 1–3 đạt 5% trên giống nhiễm, hoặc phun phòng '
                                 'định kỳ lúc đòng trổ lác đác 5% khi thời tiết có sương mù.',
           'active_ingredients': ['Tricyclazole (đặc trị nội hấp chặn xâm nhiễm)',
                                  'Isoprothiolane (lưu dẫn hai chiều, phục hồi rễ & lá)',
                                  'Fenoxanil (hiệu lực cao với đạo ôn cổ bông)',
                                  'Azoxystrobin / Trifloxystrobin (nhóm Strobilurin phổ rộng)',
                                  'Kasugamycin (kháng sinh sinh học trừ nấm & vi khuẩn)'],
           'ipm_nutrition': 'Tuyệt đối ngưng bón đạm (Urê) và không phun phân bón lá giàu đạm khi '
                            'chớm thấy vết chấm kim. Duy trì mực nước ruộng 3–5 cm ổn định (ruộng '
                            'khô hạn làm cây giảm hấp thu Silic, khiến bệnh bùng phát gấp 2–3 '
                            'lần). Bổ sung Kali và Canxi-Silic giúp cứng vách biểu bì.',
           'scouting_tips': ['Ưu tiên kiểm tra các khu vực lúa xanh tốt bầm đen (góc ruộng khuất '
                             'gió, chỗ trũng đọng phân đạm, gần hàng cây che bóng).',
                             'Quan sát mặt trên lá bánh tẻ từ sáng sớm: tìm các chấm nhỏ màu xanh '
                             'xám úng nước trước khi biến thành hình mắt én.',
                             'Ở giai đoạn trổ, vạch kiểm tra kỹ vị trí cổ bông và đốt thân trên '
                             'cùng xem có vết thâm nâu xám hay lớp mốc xám mịn không.',
                             'Khi chụp ảnh gửi AI: giữ khoảng cách 10–15 cm vuông góc mặt lá để '
                             'lấy rõ tâm xám trắng và viền nâu hình thoi.'],
           'differential': [{'compare_slug': 'brown-spot',
                             'compare_name': 'Bệnh đốm nâu (Brown Spot)',
                             'this_trait': 'Vết hình thoi nhọn hai đầu (mắt én), tâm xám trắng rõ '
                                           'rệt, hay bùng phát ở ruộng thừa đạm.',
                             'other_trait': 'Đốm tròn hoặc bầu dục đều, màu nâu sẫm đồng nhất kèm '
                                            'quầng vàng, hay gặp ở đất nghèo Kali/phèn.'},
                            {'compare_slug': 'sheath-blight',
                             'compare_name': 'Bệnh khô vằn (Sheath Blight)',
                             'this_trait': 'Xuất hiện trực tiếp trên phiến lá, đốt thân và cổ '
                                           'bông; vết nhỏ sắc nét dạng thoi.',
                             'other_trait': 'Xuất phát từ bẹ lá sát mặt nước lan dần lên, vết '
                                            'loang lớn vằn vện như da hổ.'}]}},
 {'key': 'Bacterial Leaf Blight',
  'slug': 'bacterial-leaf-blight',
  'icon': '🍂',
  'name_vi': 'Bệnh bạc lá / Cháy lá',
  'scientific': 'Xanthomonas oryzae pv. oryzae (vi khuẩn)',
  'summary': 'Bệnh do vi khuẩn, thường nặng sau mưa bão, gió mạnh và khi ruộng bón thừa đạm. Lá '
             'cháy từ mép và chóp lá, có thể làm giảm mạnh năng suất.',
  'short_cause': 'Vi khuẩn Xanthomonas oryzae pv. oryzae',
  'short_symptoms': 'Vết bệnh bắt đầu từ rìa mép lá màu xanh đậm úng nước, sau đó chuyển sang màu '
                    'xám trắng hoặc vàng rơm, rìa lượn sóng.',
  'short_treatment': 'Tháo cạn nước, ngừng bón đạm, phun thuốc đặc trị vi khuẩn như Bronopol, '
                     'Ningnanmycin hoặc hoạt chất gốc đồng.',
  'show_on_home': True,
  'display_order': 2,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Vi khuẩn Xanthomonas oryzae pv. oryzae xâm nhập qua thủy khổng ở mép lá và '
                      'qua các vết xây xát (do gió bão, nhổ cấy mạ). Bệnh lan theo nước tưới, nước '
                      'mưa bắn, rơm rạ và hạt giống nhiễm; mầm bệnh còn tồn tại trên cỏ dại và gốc '
                      'rạ.'},
             {'title': 'Mức độ ảnh hưởng',
              'text': 'Bệnh có thể xuất hiện từ giai đoạn đẻ nhánh đến trổ. Ruộng bị nặng lá khô '
                      'sớm, hạt lép lửng nhiều, nhất là trên giống nhiễm và ruộng bón nhiều đạm '
                      'sau mưa bão.'},
             {'title': 'Dễ nhầm với',
              'text': 'Bệnh cháy bìa lá (Leaf Scald) và cháy lá do thiếu dinh dưỡng. Bạc lá có vết '
                      'úng nước xanh đậm lúc đầu, mép vết lượn sóng rõ và có thể có giọt khuẩn '
                      'dịch vàng vào sáng sớm.'},
             {'title': 'Lưu ý quản lý',
              'text': 'Đây là bệnh do vi khuẩn nên thuốc trừ nấm thông thường không có tác dụng. '
                      'Biện pháp chính là giống kháng, bón đạm hợp lý và vệ sinh đồng ruộng.'},
             {'title': 'Phương pháp kiểm tra nhanh bằng cốc nước ngoài đồng',
              'text': 'Để phân biệt tức thì bạc lá vi khuẩn với cháy lá do nấm hoặc ngộ độc '
                      'phèn/khô hạn: cắt ngang đoạn lá tiếp giáp giữa mô bệnh và mô khỏe (dài 2–3 '
                      'cm), nhúng đầu cắt vào ly nước sạch trong suốt đặt nơi đủ sáng. Sau vài '
                      'phút, dịch vi khuẩn màu trắng đục sẽ tuôn ra thành luồng mảnh từ mạch dẫn '
                      'xuống đáy ly.'},
             {'title': 'Nguyên tắc dùng thuốc đặc thù cho vi khuẩn',
              'text': 'Các loại thuốc trừ nấm thông thường (như Tricyclazole, Hexaconazole, '
                      'Validamycin) hoàn toàn không diệt được vi khuẩn Xanthomonas. Phải dùng đúng '
                      'nhóm thuốc đặc trị vi khuẩn và không pha trộn chung phân bón lá lúc bệnh '
                      'đang lây lan.'}],
  'causes': ['Do vi khuẩn Xanthomonas oryzae pv. oryzae gây ra.',
             'Vi khuẩn tồn tại trong hạt giống, rơm rạ, gốc rạ nhiễm bệnh và trên cỏ dại họ hòa '
             'thảo quanh bờ ruộng.',
             'Xâm nhập qua thủy khổng ở rìa lá hoặc qua vết thương cơ giới trên lá do gió bão, côn '
             'trùng hay quá trình nhổ cấy.',
             'Bón thừa phân đạm làm mô lá mềm yếu, tạo điều kiện cho vi khuẩn nhân lên nhanh.'],
  'symptoms': ['Vết úng nước màu xanh đậm ở mép hoặc chóp lá, sau đó chuyển vàng rơm đến xám '
               'trắng.',
               'Mép vết bệnh lượn sóng, ranh giới giữa mô bệnh và mô khỏe khá rõ.',
               'Sáng sớm có thể thấy giọt dịch màu vàng đục (khuẩn dịch) trên vết bệnh.',
               'Bệnh nặng làm cả lá khô trắng, hạt lép lửng.',
               'Ở giai đoạn mạ – đẻ nhánh sớm (thể héo xanh Kresek): toàn bộ lá cuốn dọc, héo xanh '
               'xám rồi chết rụi cả dảnh như bị sâu đục thân.',
               'Buổi sáng sớm ẩm ướt xuất hiện các hạt dịch vi khuẩn tròn nhỏ màu vàng hổ phách '
               'bám dọc rìa vết bệnh, khi nắng lên khô cứng lại thành hạt nhỏ.'],
  'conditions': ['Bón thừa đạm, ruộng sạ dày, nhiều nước.',
                 'Mưa bão, gió làm lá xây xát, vi khuẩn dễ xâm nhập.',
                 'Giống nhiễm, mạ bị xây xát khi nhổ cấy.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Chọn giống kháng hoặc ít nhiễm; dùng hạt giống sạch bệnh.',
                          'Tránh làm mạ bị xây xát khi nhổ và cấy.'],
              'treat': ['Nhổ bỏ và tiêu hủy cây mạ có triệu chứng trước khi cấy.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Bón phân cân đối N-P-K, chia nhỏ lượng đạm, không bón thừa.',
                          'Giữ mật độ sạ cấy vừa phải để ruộng thông thoáng.'],
              'treat': ['Khi vừa xuất hiện ổ bệnh: ngưng bón đạm, tháo bớt nước ruộng.',
                        'Có thể dùng thuốc đặc trị vi khuẩn theo khuyến cáo của cán bộ BVTV.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Theo dõi ruộng sau mưa bão; phòng sớm khi dự báo có bão hoặc mưa kéo '
                          'dài.',
                          'Không bón đạm muộn.'],
              'treat': ['Phun thuốc ngay sau mưa bão ở ruộng đã có bệnh hoặc giống nhiễm.',
                        'Giữ mực nước hợp lý, tránh ngập sâu kéo dài.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Thu gom, xử lý rơm rạ và dọn cỏ dại là vật chủ phụ.',
                          'Cày vùi gốc rạ, để đất phơi ải giữa hai vụ.'],
              'treat': ['Ở giai đoạn này phun thuốc ít hiệu quả; ưu tiên thu hoạch đúng thời '
                        'điểm.']}],
  'images': [{'src': '/diseases/bacterial-leaf-blight/bac-la-1.webp',
              'caption': 'Lá lúa bị bạc lá (cháy lá do vi khuẩn)'},
             {'src': '/diseases/bacterial-leaf-blight/chay-bia-la-1.jpg',
              'caption': 'Vết cháy dọc mép lá do vi khuẩn bạc lá'},
             {'src': '/diseases/bacterial-leaf-blight/bacterial-leaf-blight-demo-1.jpg',
              'caption': 'Vết cháy bạc lá lan dọc từ rìa mép lá với ranh giới lượn sóng'},
             {'src': '/diseases/bacterial-leaf-blight/bacterial-leaf-blight-demo-2.jpg',
              'caption': 'Mô lá chuyển màu vàng rơm đến xám trắng do vi khuẩn bạc lá'},
             {'src': '/diseases/bacterial-leaf-blight/bacterial-leaf-blight-demo-3.jpg',
              'caption': 'Triệu chứng cháy dọc hai bên mép phiến lá lúa ngoài đồng'},
             {'src': '/diseases/bacterial-leaf-blight/bacterial-leaf-blight-demo-4.jpg',
              'caption': 'Lá lúa khô bạc từ chóp lan dần xuống phiến lá'}],
  'meta': {'pathogen_type': 'Vi khuẩn Gram âm (Xanthomonas)',
           'severity': 'Cao – Rất cao (Đặc biệt vụ Mùa / Hè Thu mưa bão)',
           'severity_tone': 'danger',
           'yield_loss': '20% – 50% (lép lửng nặng nếu cháy lá đòng sớm)',
           'affected_parts': 'Chóp lá, hai rìa mép phiến lá và đặc biệt là bộ lá đòng',
           'peak_stage': 'Cuối đẻ nhánh đến Làm đòng – trổ chín sữa (nhất là ngay sau mưa giông, '
                         'bão)',
           'transmission': 'Nước mưa bắn, gió bão cọ xát gây vết thương, nước tưới chảy tràn giữa '
                           'các ruộng',
           'weather_trigger': 'Nhiệt độ cao 26–34°C kèm mưa to gió lớn, ẩm độ cao và trời âm u sau '
                              'bão',
           'economic_threshold': 'Thăm ruộng ngay trong vòng 24–48 giờ sau mưa bão hoặc gió giật '
                                 'mạnh; xử lý khóa ổ bệnh ngay khi thấy mép lá chuyển xanh tái úng '
                                 'nước hoặc xuất hiện giọt dịch vi khuẩn vàng đục buổi sáng.',
           'active_ingredients': ['Bronopol (diệt khuẩn tiếp xúc mạnh, làm khô nhanh vết bệnh)',
                                  'Ningnanmycin / Kasugamycin (kháng sinh sinh học nội hấp)',
                                  'Bismerthiazol / Oxolinic acid (chuyên trị vi khuẩn bạc lá & lép '
                                  'vàng)',
                                  'Copper Hydroxide / Copper Oxychloride (gốc đồng bảo vệ bề mặt, '
                                  'lưu ý liều lượng giai đoạn trổ)'],
           'ipm_nutrition': 'Khi chớm bệnh: lập tức ngưng mọi loại phân đạm và phân bón lá có N/vi '
                            'lượng kích thích sinh trưởng; rút cạn bớt nước ruộng (chỉ giữ ẩm mặt '
                            'đất) để hạn chế vi khuẩn theo nước lây lan; rải vôi bột hoặc bổ sung '
                            'Kali Clorua (5–7 kg/sào) giúp se khô vết thương mô lá.',
           'scouting_tips': ['Đi thăm đồng vào lúc 6h00 – 7h30 sáng sớm khi chưa tan sương: quan '
                             'sát mặt dưới hoặc rìa vết bệnh sẽ thấy các giọt keo nhỏ tròn màu '
                             'vàng đục như trứng cá (khuẩn dịch) — đây là dấu hiệu chắc chắn 100% '
                             'của bệnh bạc lá vi khuẩn.',
                             'Kiểm tra kỹ đầu nguồn nước chảy vào ruộng và các dải lúa sát bờ đón '
                             'gió bão.',
                             'Cắt một đoạn lá nghi bệnh cắm vào cốc nước trong suốt 5–10 phút: nếu '
                             'thấy dòng dịch đục trắng chảy từ vết cắt xuống nước thì chắc chắn là '
                             'vi khuẩn bạc lá.',
                             'Khi chụp ảnh gửi AI: chụp rõ phần ranh giới lượn sóng giữa vùng cháy '
                             'vàng xám ở mép lá và phần mô lá còn xanh bên trong.'],
           'differential': [{'compare_slug': 'leaf-scald',
                             'compare_name': 'Bệnh cháy bìa lá do nấm (Leaf Scald)',
                             'this_trait': 'Mép vết bệnh lượn sóng dọc rìa lá, vùng tiếp giáp xanh '
                                           'tái úng nước, có giọt khuẩn dịch vàng buổi sáng.',
                             'other_trait': 'Vết cháy có các đường viền vân mây đồng tâm xen kẽ '
                                            'nâu sẫm – nâu nhạt như vảy cá, không có giọt khuẩn '
                                            'dịch.'},
                            {'compare_slug': 'narrow-brown-spot',
                             'compare_name': 'Bệnh đốm nâu hẹp (Narrow Brown Spot)',
                             'this_trait': 'Mảng cháy lớn chạy dọc từ mép và chóp lá vào trong '
                                           'phiến lá.',
                             'other_trait': 'Các vệt sọc nhỏ ngắn (2–10 mm) nằm rải rác song song '
                                            'gân lá khắp phiến lá.'}]}},
 {'key': 'Sheath Blight',
  'slug': 'sheath-blight',
  'icon': '🐅',
  'name_vi': 'Bệnh khô vằn',
  'scientific': 'Rhizoctonia solani (nấm)',
  'summary': 'Bệnh bắt đầu từ bẹ lá sát mặt nước rồi lan lên trên. Phát triển nhanh khi ruộng dày, '
             'ẩm độ cao và bón nhiều đạm.',
  'short_cause': 'Nấm Rhizoctonia solani',
  'short_symptoms': 'Vết loang lổ hình da hổ/vằn vện màu xám lục viền nâu xuất hiện ở bẹ lá sát '
                    'mặt nước, sau lan lên phiến lá.',
  'short_treatment': 'Không sạ quá dày, bón phân cân đối, phun thuốc chứa Validamycin, '
                     'Hexaconazole hoặc Validamycin phối hợp.',
  'show_on_home': True,
  'display_order': 3,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Nấm Rhizoctonia solani. Hạch nấm tồn tại trong đất và rơm rạ, nổi theo nước '
                      'ruộng rồi bám vào bẹ lá sát mặt nước. Bệnh lan từ dảnh này sang dảnh khác '
                      'khi các bẹ lá tiếp xúc nhau.'},
             {'title': 'Mức độ ảnh hưởng',
              'text': 'Bệnh nặng ở ruộng sạ cấy dày, bón nhiều đạm và ẩm độ cao; có thể làm khô '
                      'lá, giảm độ chắc hạt và gây đổ ngã.'},
             {'title': 'Dễ nhầm với',
              'text': 'Đạo ôn đốt thân và các vết thối bẹ do nguyên nhân khác. Khô vằn có vết '
                      'loang vằn vện bắt đầu ở bẹ lá sát mặt nước và có thể thấy hạch nấm nhỏ màu '
                      'nâu.'},
             {'title': 'Lưu ý quản lý',
              'text': 'Giảm mật độ, bón đạm hợp lý và rút nước giữa vụ giúp giảm ẩm độ gốc. Khi '
                      'cần dùng thuốc, nên phun tập trung vào gốc và bẹ lá.'},
             {'title': 'Sức sống dai dẳng của hạch nấm trong đất',
              'text': 'Hạch nấm Rhizoctonia solani có vỏ dày cứng, chịu đựng được điều kiện khô '
                      'hạn giữa hai vụ tới trên 1–2 năm trong đất ruộng. Ngay khi cày bừa đưa nước '
                      'vào làm đất vụ mới, hàng vạn hạch nấm nổi lên mặt nước, dạt theo gió tấp '
                      'vào góc ruộng và bám vào bẹ mạ để khởi phát chu kỳ bệnh mới.'},
             {'title': 'Kỹ thuật phun thuốc quyết định hiệu quả',
              'text': 'Do ổ nấm nằm sâu dưới tán lá rậm sát mặt nước, nếu chỉ quơ béc phun sương '
                      'mịn lướt trên ngọn lá thì hơn 70% lượng thuốc bị cản lại, bệnh vẫn âm ỉ leo '
                      'lên lá đòng. Cần dùng đủ lượng nước (400–500 lít/ha) và hướng vòi phun sâu '
                      'vào thân bẹ.'}],
  'causes': ['Do nấm Rhizoctonia solani gây ra.',
             'Hạch nấm lưu tồn rất lâu trong đất và tàn dư gốc rạ; khi làm đất ngập nước, hạch nấm '
             'nổi lên mặt nước và bám vào bẹ lá.',
             'Sợi nấm phát triển từ bẹ lá sát mặt nước, lan dần lên các lá tầng trên và lây sang '
             'dảnh bên cạnh qua tiếp xúc trực tiếp.',
             'Gieo sạ dày, tán lá rậm rạp thiếu ánh sáng kết hợp bón thừa đạm làm bẹ lá mềm, tạo '
             'môi trường lý tưởng cho nấm xâm nhiễm.'],
  'symptoms': ['Vết loang lổ giống da cọp, xám xanh đến nâu, viền nâu, thường ở bẹ lá sát mặt '
               'nước.',
               'Vết lan lên bẹ và phiến lá phía trên.',
               'Có thể thấy hạch nấm màu nâu, dễ rơi và nổi trên mặt nước.',
               'Bệnh nặng gây khô lá, đổ ngã, hạt lép.',
               'Các vết bệnh liên kết thành đám lớn loang lổ như bản đồ hoặc da hổ bao quanh bẹ lá '
               'làm bẹ thối rữa, phiến lá phía trên vàng úa và táp khô.',
               'Trên bề mặt bẹ khô xuất hiện tơ nấm trắng mịn lúc ẩm và kết đặc thành các hạch nấm '
               'màu nâu đen dễ bong rơi xuống mặt nước.'],
  'conditions': ['Sạ cấy dày, ruộng rậm, ẩm độ cao.',
                 'Bón thừa đạm; hạch nấm tồn tại trong đất và trôi theo nước.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Dọn sạch rơm rạ, cỏ dại; vớt bỏ hạch nấm trôi nổi khi làm đất.',
                          'Không gieo sạ quá dày.'],
              'treat': ['Chưa cần dùng thuốc; tập trung vệ sinh đồng ruộng.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Giữ mật độ vừa phải; bón cân đối N-P-K, không thừa đạm.',
                          'Quản lý nước hợp lý, có thể rút nước giữa vụ để giảm ẩm độ gốc.'],
              'treat': ['Khi vết bệnh vừa xuất hiện ở gốc: ngưng bón đạm, hạ mực nước và theo dõi '
                        'tốc độ lan.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Giữ ruộng thông thoáng; theo dõi tỉ lệ dảnh bị bệnh, đặc biệt sau mưa '
                          'nhiều.'],
              'treat': ['Phun thuốc trừ nấm theo ngưỡng và hướng dẫn của cán bộ BVTV, tập trung '
                        'phun vào gốc, bẹ lá.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Cày vùi gốc rạ, vệ sinh đồng ruộng sau thu hoạch để giảm hạch nấm vụ '
                          'sau.'],
              'treat': ['Phun thuốc giai đoạn này ít hiệu quả; thu hoạch đúng thời điểm.']}],
  'images': [{'src': '/diseases/sheath-blight/sheath-blight-demo-1.jpg',
              'caption': 'Vết bệnh khô vằn loang lổ hình da hổ trên bẹ và phiến lá'},
             {'src': '/diseases/sheath-blight/sheath-blight-demo-2.jpg',
              'caption': 'Đốm vằn màu xám lục viền nâu sẫm đặc trưng của nấm Rhizoctonia solani'},
             {'src': '/diseases/sheath-blight/sheath-blight-demo-3.jpg',
              'caption': 'Các vết loang vằn vện liên kết lan dần từ bẹ lá lên tầng lá trên'},
             {'src': '/diseases/sheath-blight/sheath-blight-demo-4.jpg',
              'caption': 'Triệu chứng khô vằn phát triển mạnh trong điều kiện tán lúa rậm ẩm'},
             {'src': '/diseases/sheath-blight/sheath-blight-demo-5.jpg',
              'caption': 'Bề mặt vết bệnh khô vằn tâm xám trắng viền nâu rõ rệt'},
             {'src': '/diseases/sheath-blight/sheath-blight-demo-6.jpg',
              'caption': 'Tổn thương khô vằn làm khô cháy bẹ và phiến lá lúa'}],
  'meta': {'pathogen_type': 'Nấm đảm sinh hạch (Rhizoctonia solani)',
           'severity': 'Cao (Phổ biến trên lúa cao sản sạ dày)',
           'severity_tone': 'warning',
           'yield_loss': '15% – 40% (gây đổ ngã hàng loạt và lép lửng tầng bông)',
           'affected_parts': 'Bẹ lá gốc sát mặt nước, sau lan lên bẹ lá trên, phiến lá và cả lá '
                             'đòng',
           'peak_stage': 'Cuối đẻ nhánh – Đứng cái làm đòng đến Trổ chín',
           'transmission': 'Hạch nấm nổi trôi theo nước ruộng bám vào bẹ lá và sợi nấm bò trực '
                           'tiếp giữa các dảnh tiếp xúc',
           'weather_trigger': 'Nhiệt độ cao 28–32°C, ẩm độ trong tán lá > 95%, mưa nắng xen kẽ và '
                              'ruộng sạ dày rậm rạp',
           'economic_threshold': 'Vạch gốc kiểm tra định kỳ từ giai đoạn đứng cái: tiến hành phun '
                                 'trừ tập trung vào vùng gốc bẹ khi tỷ lệ dảnh có vết bệnh đạt '
                                 'trên 10–15% (giai đoạn đòng) hoặc có xu hướng leo lên lá thứ 3 '
                                 'từ trên xuống.',
           'active_ingredients': ['Validamycin (kháng sinh sinh học ức chế kéo dài sợi nấm khô '
                                  'vằn)',
                                  'Hexaconazole / Propiconazole / Difenoconazole (nhóm Triazole '
                                  'nội hấp mạnh)',
                                  'Azoxystrobin + Difenoconazole (phối hợp vừa trừ khô vằn vừa '
                                  'dưỡng bộ lá đòng, ngừa lem lép hạt)',
                                  'Thifluzamide / Pencycuron (hiệu lực kéo dài đặc trị nấm '
                                  'Rhizoctonia)'],
           'ipm_nutrition': 'Mật độ gieo sạ hợp lý (80–120 kg/ha) hoặc cấy hàng rộng hàng hẹp để '
                            'ánh nắng chiếu tới gốc. Áp dụng tưới "ướt – khô xen kẽ" (rút nước '
                            'phơi ruộng nhẹ cuối đẻ nhánh) để hạ ẩm độ vùng bẹ gốc và làm chìm/bất '
                            'hoạt hạch nấm.',
           'scouting_tips': ['Không chỉ nhìn trên mặt tán lá: phải rẽ khóm lúa ra quan sát phần bẹ '
                             'lá sát mặt nước (cách mặt nước 2–10 cm), nhất là những đám lúa rậm '
                             'xanh mướt.',
                             'Tìm vết đốm bầu dục màu lục tối hoặc xám trắng có viền nâu tím ngoằn '
                             'ngoèo như vết da cọp/vằn hổ.',
                             'Quan sát kỹ trên bề mặt vết bệnh già sẽ thấy các hạt hạch nấm tròn '
                             'dẹt màu nâu sẫm (to bằng hạt cải/hạt tiêu) bám lỏng lẻo rất dễ rụng '
                             'xuống nước.',
                             'Khi phun thuốc bắt buộc phải rẽ hàng hoặc hạ thấp cần phun hướng vào '
                             'phần bẹ gốc thì thuốc mới tiếp xúc được ổ nấm.'],
           'differential': [{'compare_slug': 'blast',
                             'compare_name': 'Bệnh đạo ôn cổ bẹ / đốt thân (Blast)',
                             'this_trait': 'Mảng loang lớn hình mây/da hổ không định hình, khởi '
                                           'phát từ bẹ gốc sát nước, có hạch nấm nâu.',
                             'other_trait': 'Vết thâm đen gọn tại khớp đốt thân hoặc hình thoi mắt '
                                            'én trên phiến lá, không sinh hạch nấm tròn.'},
                            {'compare_slug': 'leaf-scald',
                             'compare_name': 'Bệnh cháy bìa lá (Leaf Scald)',
                             'this_trait': 'Lan từ gốc và bẹ lá ngược lên tầng lá trên; vằn loang '
                                           'lổ không đều.',
                             'other_trait': 'Bắt đầu từ chóp nhọn hoặc mép phiến lá tầng trên lan '
                                            'xuống với vân gợn sóng đồng tâm.'}]}},
 {'key': 'Brown Spot',
  'slug': 'brown-spot',
  'icon': '🟤',
  'name_vi': 'Bệnh đốm nâu',
  'scientific': 'Bipolaris oryzae (Cochliobolus miyabeanus) (nấm)',
  'summary': 'Bệnh thường nặng trên ruộng thiếu dinh dưỡng (đặc biệt kali, silic), đất nghèo hoặc '
             'ruộng bị khô hạn. Làm giảm chất lượng hạt, hạt lem lép.',
  'short_cause': 'Nấm Bipolaris oryzae (Cochliobolus miyabeanus)',
  'short_symptoms': 'Đốm tròn hoặc bầu dục màu nâu sẫm trên phiến lá, hạt lúa bị lem đốm nâu.',
  'short_treatment': 'Bón phân cân đối N-P-K, bổ sung kali và vôi khử chua, phun thuốc chứa '
                     'Mancozeb, Azoxystrobin hoặc Difenoconazole.',
  'show_on_home': True,
  'display_order': 4,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Nấm Bipolaris oryzae. Nấm tồn tại trong hạt giống và tàn dư cây trồng, bào '
                      'tử phát tán theo gió. Bệnh thường phản ánh cây bị bất lợi về dinh dưỡng '
                      'hoặc nước.'},
             {'title': 'Mức độ ảnh hưởng',
              'text': 'Bệnh nặng trên đất nghèo dinh dưỡng, thiếu kali hoặc khô hạn. Hạt bị lem '
                      'làm giảm chất lượng gạo; mầm bệnh trên hạt có thể làm mạ yếu hoặc chết.'},
             {'title': 'Dễ nhầm với',
              'text': 'Bệnh đốm nâu hẹp (vết dài, hẹp, song song gân lá) và bệnh đạo ôn (vết hình '
                      'thoi, tâm xám trắng).'},
             {'title': 'Lưu ý quản lý',
              'text': 'Cải thiện dinh dưỡng đất (đặc biệt kali) và tưới nước đều thường giúp giảm '
                      'bệnh bền vững hơn là chỉ dùng thuốc.'},
             {'title': 'Mối liên hệ mật thiết với ngộ độc rễ & đất nghèo Kali',
              'text': 'Trên thực tế đồng ruộng, bệnh đốm nâu hiếm khi bùng phát đơn độc nếu cây '
                      'lúa khỏe. Khi đất thiếu Kali, Silic, sắt/mangan mất cân đối hoặc rễ bị ngộ '
                      'độc phèn/hữu cơ không hút được dinh dưỡng, sức đề kháng mô lá suy sụp khiến '
                      'nấm Bipolaris oryzae tấn công đồng loạt.'},
             {'title': 'Tác hại trực tiếp lên phẩm chất thương phẩm của hạt gạo',
              'text': 'Khi nấm xâm nhiễm lên bông tạo chứng "lem lép hạt", sợi nấm không chỉ làm '
                      'hạt lửng nhẹ cân mà còn xuyên qua vỏ trấu vào nội nhũ tạo vết đen trên hạt '
                      'gạo trắng, làm gạo dễ gãy nát khi xay xát và giảm giá trị xuất khẩu.'}],
  'causes': ['Do nấm Bipolaris oryzae (Cochliobolus miyabeanus) gây ra.',
             'Nguồn bệnh sơ cấp nằm trong hạt giống nhiễm nấm (gây thối mầm, chết cây con) và tàn '
             'dư rơm rạ vụ trước.',
             'Đất canh tác nghèo dinh dưỡng, thiếu hụt kali, silic, mangan hoặc đất bị ngộ độc '
             'phèn, ngộ độc hữu cơ làm rễ kém phát triển.',
             'Ruộng bị khô hạn hoặc quản lý nước không đồng đều làm cây lúa suy yếu, giảm sức đề '
             'kháng tự nhiên.'],
  'symptoms': ['Đốm tròn hoặc bầu dục màu nâu, viền vàng nhạt trên phiến lá.',
               'Nhiều đốm liên kết làm lá khô cháy.',
               'Trên hạt: đốm nâu đen, hạt lem lép, giảm chất lượng gạo.',
               'Cây con có thể bị chết khi nhiễm nặng.',
               'Vết bệnh trưởng thành hình bầu dục kích thước bằng hạt vừng (mè), giữa màu nâu xám '
               'nhạt hơn rìa nâu sẫm, bao ngoài bởi quầng mô lá chuyển vàng nhạt.',
               'Trên vỏ trấu hạt lúa xuất hiện các đốm nâu đen mịn như nhung làm hạt lem nhem, gạo '
               'bên trong đục phấn và giòn dễ gãy.'],
  'conditions': ['Đất nghèo dinh dưỡng, thiếu kali, silic; ruộng bị hạn.',
                 'Hạt giống nhiễm nấm, mật độ dày, ẩm độ cao.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Dùng giống sạch bệnh; xử lý hạt giống trước khi gieo.',
                          'Chuẩn bị đất tốt, bón lót cân đối.'],
              'treat': ['Nếu mạ có đốm nhiều, phun thuốc trừ nấm phù hợp theo khuyến cáo.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Bón phân cân đối N-P-K, bổ sung kali; có thể bổ sung silic.',
                          'Giữ nước đều, tránh để ruộng khô hạn kéo dài.'],
              'treat': ['Khi bệnh bắt đầu xuất hiện: bổ sung dinh dưỡng và phun thuốc trừ nấm theo '
                        'hướng dẫn nếu bệnh lan nhanh.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Không để cây thiếu kali, tránh bón thừa đạm.',
                          'Giữ ruộng thông thoáng.'],
              'treat': ['Phun thuốc trừ nấm khi bệnh có nguy cơ lan lên bông, hạt (theo khuyến '
                        'cáo).']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Thu gom, xử lý rơm rạ; không giữ hạt từ ruộng bệnh nặng làm giống.'],
              'treat': ['Thu hoạch kịp thời để hạn chế lem hạt.']}],
  'images': [{'src': '/diseases/brown-spot/brown-spot-demo-1.jpg',
              'caption': 'Các đốm nâu tròn và bầu dục phân bố rải rác trên phiến lá lúa'},
             {'src': '/diseases/brown-spot/brown-spot-demo-2.jpg',
              'caption': 'Vết đốm nâu sẫm có quầng vàng nhạt bao quanh trên lá thiếu dinh dưỡng'},
             {'src': '/diseases/brown-spot/brown-spot-demo-3.jpg',
              'caption': 'Mật độ đốm nâu dày đặc trên bề mặt phiến lá lúa'},
             {'src': '/diseases/brown-spot/brown-spot-demo-4.jpg',
              'caption': 'Triệu chứng bệnh đốm nâu giai đoạn sinh trưởng ngoài đồng ruộng'},
             {'src': '/diseases/brown-spot/brown-spot-demo-5.jpg',
              'caption': 'Cận cảnh vết đốm nâu tròn đặc trưng do nấm Bipolaris oryzae'},
             {'src': '/diseases/brown-spot/brown-spot-demo-6.jpg',
              'caption': 'Nhiều đốm bệnh nâu sẫm xuất hiện đồng loạt làm lá già khô sớm'}],
  'meta': {'pathogen_type': 'Nấm túi (Bipolaris oryzae)',
           'severity': 'Trung bình – Cao (Chỉ thị điển hình của ruộng suy kiệt dinh dưỡng)',
           'severity_tone': 'warning',
           'yield_loss': '10% – 35% (gây lem lép hạt nặng và giảm tỷ lệ gạo nguyên)',
           'affected_parts': 'Phiến lá già đến lá bánh tẻ, bẹ lá, cổ gié và vỏ trấu hạt lúa',
           'peak_stage': 'Cuối đẻ nhánh đến Làm đòng – Trổ chín (nặng nhất trên chân đất phèn, cát '
                         'nghèo, thiếu nước)',
           'transmission': 'Hạt giống mang nấm từ vụ trước (nguyên nhân chính trên mạ) và bào tử '
                           'bay theo gió từ cỏ dại, rơm rạ',
           'weather_trigger': 'Nhiệt độ 25–30°C, ẩm độ > 86%, sương đêm kéo dài kết hợp đất ruộng '
                              'khô hạn hoặc ngộ độc phèn/hữu cơ',
           'economic_threshold': 'Khi lá bánh tẻ và lá đòng xuất hiện nhiều đốm nâu có quầng vàng '
                                 'lan rộng, đặc biệt cần phun bảo vệ ở 2 thời điểm: trước trổ 5 '
                                 'ngày và sau khi trổ đều để ngăn nấm tấn công gây lem lép hạt.',
           'active_ingredients': ['Azoxystrobin + Difenoconazole (đặc trị đốm nâu và lem lép hạt '
                                  'phổ rộng)',
                                  'Propiconazole / Tebuconazole (nhóm Triazole thấm sâu diệt nấm '
                                  'nhanh)',
                                  'Mancozeb / Chlorothalonil (thuốc tiếp xúc bảo vệ đa điểm)',
                                  'Iprodione / Carbendazim (hiệu quả cao xử lý hạt giống và phun '
                                  'lá)'],
           'ipm_nutrition': 'Khác với đạo ôn (nặng khi thừa đạm), đốm nâu là "bệnh của ruộng đói '
                            'phân": cần bón thúc cân đối N-P-K, tăng cường Kali, vôi khử phèn, '
                            'phân lân và bổ sung phân bón lá giàu Kali – Silic – Kẽm – Mangan sau '
                            'khi bệnh đã dừng lây để hồi phục bộ rễ.',
           'scouting_tips': ['Quan sát kỹ bộ lá tầng dưới và lá giữa trước: đốm nâu thường có hình '
                             'tròn hoặc bầu dục như hạt vừng (mè), màu nâu sẫm đồng nhất, xung '
                             'quanh vết có quầng vàng tươi khá rõ khi soi ngược sáng.',
                             'Nhổ thử một vài bụi lúa bị đốm nâu nặng kiểm tra bộ rễ: nếu thấy '
                             'nhiều rễ đen, mùi tanh chua là ruộng đang bị ngộ độc hữu cơ/phèn làm '
                             'cây suy kiệt.',
                             'Giai đoạn trổ chín, kiểm tra vỏ trấu xem có vết chấm nâu đen dạng '
                             'nhung mịn gây lem hạt không.',
                             'Khi chụp ảnh gửi AI: đặt lá lúa phẳng và chụp rõ hình dạng đốm '
                             'tròn/bầu dục kèm quầng vàng để AI phân biệt chính xác với đạo ôn.'],
           'differential': [{'compare_slug': 'blast',
                             'compare_name': 'Bệnh đạo ôn lá (Blast)',
                             'this_trait': 'Đốm tròn hoặc bầu dục như hạt vừng, viền quầng vàng, '
                                           'nặng trên ruộng thiếu phân/nghèo Kali.',
                             'other_trait': 'Vết hình thoi nhọn hai đầu dạng mắt én, tâm xám trắng '
                                            'rõ, nặng trên ruộng dư đạm.'},
                            {'compare_slug': 'narrow-brown-spot',
                             'compare_name': 'Bệnh đốm nâu hẹp (Narrow Brown Spot)',
                             'this_trait': 'Vết dạng chấm tròn hoặc bầu dục rộng ngang (đường kính '
                                           '2–5 mm), có quầng vàng quanh đốm.',
                             'other_trait': 'Vết hẹp mảnh như gạch bút (rộng ~1 mm, dài 3–10 mm) '
                                            'chạy dọc song song gân lá.'}]}},
 {'key': 'Narrow Brown Spot',
  'slug': 'narrow-brown-spot',
  'icon': '〰️',
  'name_vi': 'Bệnh đốm nâu hẹp',
  'scientific': 'Cercospora janseana (Sphaerulina oryzina) (nấm)',
  'summary': 'Bệnh tạo vết nâu ngắn, hẹp song song gân lá, thường nặng ở giai đoạn cuối vụ và trên '
             'ruộng thiếu kali.',
  'short_cause': 'Nấm Cercospora janseana (Cercospora oryzae)',
  'short_symptoms': 'Vết bệnh dạng sọc ngắn, hẹp, chạy dọc song song theo gân lá, màu nâu đỏ hoặc '
                    'nâu nhạt.',
  'short_treatment': 'Bón phân kali đầy đủ, xử lý tàn dư cây trồng, phun phòng trừ bằng thuốc gốc '
                     'Azoxystrobin, Difenoconazole.',
  'show_on_home': True,
  'display_order': 5,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Nấm Cercospora janseana. Nấm tồn tại trên tàn dư cây trồng, bào tử phát tán '
                      'theo gió và thường gây bệnh rõ rệt sau giai đoạn trổ.'},
             {'title': 'Mức độ ảnh hưởng',
              'text': 'Bệnh thường nặng ở giai đoạn chín. Khi nặng có thể làm lá khô sớm, bẹ lá và '
                      'cổ bông bị bệnh, ảnh hưởng đến độ chắc và chất lượng hạt.'},
             {'title': 'Dễ nhầm với',
              'text': 'Bệnh đốm nâu thông thường (đốm tròn, bầu dục) và bệnh đạo ôn (vết hình '
                      'thoi). Đốm nâu hẹp có vết ngắn, hẹp, chạy song song với gân lá.'},
             {'title': 'Lưu ý quản lý',
              'text': 'Bón đủ kali, dùng giống ít nhiễm và xử lý tàn dư sau thu hoạch giúp giảm '
                      'nguồn bệnh.'},
             {'title': 'Thời gian ủ bệnh dài tạo cảm giác chủ quan',
              'text': 'Nấm Cercospora janseana có thời kỳ ủ bệnh rất dài (từ 20 đến 30 ngày sau '
                      'khi bào tử xâm nhập mới biểu hiện rõ vết gạch nâu). Do đó, dù nấm đã nhiễm '
                      'từ cuối đẻ nhánh, triệu chứng thường chỉ bộc phát rộ khi lúa đã trổ, khiến '
                      'bộ lá đòng tàn lụi đột ngột lúc đang vô gạo.'},
             {'title': 'Ảnh hưởng làm giòn cổ bông và lem gié',
              'text': 'Ngoài làm khô lá đòng sớm, nấm còn tấn công lên đốt cổ bông và cuống hạt '
                      'tạo vết nâu sẫm làm mô dẫn bị tắc nghẽn, khiến nhánh gié dễ bị gãy rụng khi '
                      'thu hoạch bằng máy gặt đập liên hợp.'}],
  'causes': ['Do nấm Cercospora janseana (Sphaerulina oryzina) gây ra.',
             'Bào tử nấm tồn tại trên tàn dư lúa vụ trước và cỏ dại, phát tán theo gió xâm nhập '
             'qua khí khổng trên lá.',
             'Đất thiếu kali hoặc mất cân đối dinh dưỡng ở giai đoạn làm đòng – trổ bông làm cây '
             'giảm khả năng chống chịu.',
             'Giống lúa mẫn cảm trồng liên tục nhiều vụ trên cùng chân ruộng làm tích lũy nguồn '
             'nấm.'],
  'symptoms': ['Vết nâu ngắn, hẹp, chạy song song với gân lá, màu nâu đỏ đến nâu nhạt.',
               'Vết trên bẹ lá và cổ bông có thể làm hạt lép, giảm chất lượng.',
               'Bệnh nặng làm lá già khô sớm.',
               'Các vết sọc nâu đỏ hẹp (dài 2–10 mm, rộng ~1 mm) bị giới hạn bởi các gân lá song '
               'song nên trông rất thẳng và sắc cạnh.',
               'Trên bẹ lá xuất hiện dạng vết lưới nâu nhạt tương tự trên phiến lá, làm bẹ lá đòng '
               'khô táp sớm giai đoạn chín sáp.'],
  'conditions': ['Thiếu kali, đất nghèo dinh dưỡng; ruộng cuối vụ.', 'Giống nhiễm và ẩm độ cao.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Dùng giống sạch bệnh; chuẩn bị đất tốt, bón lót cân đối.'],
              'treat': ['Thường chưa cần dùng thuốc ở giai đoạn này.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Bón cân đối N-P-K, bổ sung kali đầy đủ.',
                          'Giữ nước hợp lý, tránh ruộng khô hạn.'],
              'treat': ['Chưa cần xử lý nếu bệnh nhẹ; theo dõi định kỳ.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Tăng cường kali, theo dõi bệnh trên lá đòng và bẹ lá.'],
              'treat': ['Phun thuốc trừ nấm theo khuyến cáo khi bệnh có nguy cơ lan lên lá đòng và '
                        'bông.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Xử lý tàn dư cây trồng sau thu hoạch.',
                          'Cân nhắc giống ít nhiễm cho vụ sau.'],
              'treat': ['Thu hoạch đúng thời điểm để giảm thiệt hại.']}],
  'images': [{'src': '/diseases/narrow-brown-spot/narrow-brown-spot-demo-1.jpg',
              'caption': 'Các vệt sọc nâu ngắn, hẹp chạy dọc song song với gân lá lúa'},
             {'src': '/diseases/narrow-brown-spot/narrow-brown-spot-demo-2.jpg',
              'caption': 'Cận cảnh vết đốm nâu hẹp màu nâu đỏ đặc trưng trên phiến lá'},
             {'src': '/diseases/narrow-brown-spot/narrow-brown-spot-demo-3.jpg',
              'caption': 'Triệu chứng sọc nâu hẹp phân bố dày dọc theo mạch gân lá'},
             {'src': '/diseases/narrow-brown-spot/narrow-brown-spot-demo-4.jpg',
              'caption': 'Lá lúa nhiễm bệnh đốm nâu hẹp giai đoạn cuối vụ'},
             {'src': '/diseases/narrow-brown-spot/narrow-brown-spot-demo-5.jpg',
              'caption': 'So sánh các vệt nâu hẹp kéo dài dọc gân với mô lá xanh xung quanh'},
             {'src': '/diseases/narrow-brown-spot/narrow-brown-spot-demo-6.jpg',
              'caption': 'Nhiều vết sọc nâu hẹp liên kết gây vàng khô phiến lá'}],
  'meta': {'pathogen_type': 'Nấm túi (Cercospora janseana)',
           'severity': 'Trung bình (Thường bùng phát mạnh giai đoạn cuối vụ)',
           'severity_tone': 'moderate',
           'yield_loss': '10% – 25% (làm khô sớm lá đòng, giòn gãy cổ bông và lửng hạt)',
           'affected_parts': 'Phiến lá (nhất là lá già và lá đòng cuối vụ), bẹ lá, nhánh gié và vỏ '
                             'hạt',
           'peak_stage': 'Làm đòng – Trổ bông đến Chín sáp (từ 55 ngày sau sạ trở đi)',
           'transmission': 'Bào tử phát tán theo gió từ tàn dư rơm rạ, lúa chét và cỏ dại quanh '
                           'ruộng',
           'weather_trigger': 'Nhiệt độ 25–28°C, ẩm độ cao kết hợp chân đất thiếu hụt Kali giai '
                              'đoạn nuôi đòng – nuôi hạt',
           'economic_threshold': 'Theo dõi mật độ vết gạch nâu trên 3 lá trên cùng (đặc biệt lá '
                                 'đòng) giai đoạn đòng già – trổ: phun bảo vệ khi vết bệnh xuất '
                                 'hiện dày và có xu hướng lan lên bẹ lá đòng.',
           'active_ingredients': ['Propiconazole / Difenoconazole (hiệu lực rất cao với nấm '
                                  'Cercospora)',
                                  'Azoxystrobin / Trifloxystrobin (bảo vệ xanh lá đòng, chặn bào '
                                  'tử nảy mầm)',
                                  'Carbendazim / Thiophanate-methyl (nhóm Benzimidazole nội hấp)',
                                  'Hexaconazole (phun kết hợp phòng khô vằn và đốm nâu hẹp cuối '
                                  'vụ)'],
           'ipm_nutrition': 'Chú trọng bón đón đòng đúng thời điểm với lượng Kali đầy đủ (tránh '
                            'hụt Kali giai đoạn nuôi hạt làm lá già hóa nhanh). Cày vùi gốc rạ, '
                            'diệt sạch lúa chét (lúa tái sinh) vì đây là cầu nối lưu giữ nấm '
                            'Cercospora giữa các vụ.',
           'scouting_tips': ['Nhìn kỹ theo chiều dọc gân lá: vết bệnh là các đoạn gạch thẳng ngắn, '
                             'rất hẹp (rộng chỉ 1–1.5 mm, dài 2–10 mm) màu nâu đỏ hoặc nâu gỉ sắt '
                             'nằm kẹp giữa hai gân lá song song.',
                             'Trên giống lúa nhiễm nặng, các gạch nâu nối đuôi nhau thành sọc dài '
                             'làm lá khô vàng từ dưới lên; trên giống hơi kháng, vết ngắn sẫm màu '
                             'và hẹp hơn.',
                             'Kiểm tra thêm phần bẹ lá đòng ("đốm vạch bẹ") và cổ gié giai đoạn '
                             'lúa cong trái me.',
                             'Khi chụp ảnh gửi AI: lấy nét cận cảnh để thấy rõ các đường gạch nâu '
                             'song song theo sớ gân lá.'],
           'differential': [{'compare_slug': 'brown-spot',
                             'compare_name': 'Bệnh đốm nâu (Brown Spot)',
                             'this_trait': 'Vết hẹp dài như nét gạch bút chạy dọc song song gân '
                                           'lá, không có tâm tròn to.',
                             'other_trait': 'Đốm hình tròn hoặc bầu dục bầu bĩnh như hạt vừng, '
                                            'thường có quầng vàng rõ.'},
                            {'compare_slug': 'bacterial-leaf-blight',
                             'compare_name': 'Bệnh bạc lá / Cháy lá (Bacterial Leaf Blight)',
                             'this_trait': 'Hàng trăm gạch nâu nhỏ ngắn rải đều trên phiến lá giữa '
                                           'các mạch gân.',
                             'other_trait': 'Vệt cháy lớn liên tục chạy dọc sát rìa mép lá với '
                                            'đường viền lượn sóng.'}]}},
 {'key': 'Leaf Scald',
  'slug': 'leaf-scald',
  'icon': '🧨',
  'name_vi': 'Bệnh cháy bìa lá',
  'scientific': 'Microdochium oryzae (Rhynchosporium oryzae) (nấm)',
  'summary': 'Bệnh thường bắt đầu từ chóp hoặc mép lá, lan vào trong tạo các dải gợn sóng. Phát '
             'triển mạnh khi bón nhiều đạm, trời mát, ẩm.',
  'short_cause': 'Nấm Microdochium oryzae (Rhynchosporium oryzae)',
  'short_symptoms': 'Vết bệnh từ chóp lá hoặc mép lá lan xuống thành các vệt gợn sóng xen kẽ các '
                    'dải màu nâu nhạt và nâu sẫm như vảy cá.',
  'short_treatment': 'Vệ sinh đồng ruộng, tránh bón thừa đạm, phun thuốc có hoạt chất Benomyl, '
                     'Carbendazim hoặc Propiconazole.',
  'show_on_home': True,
  'display_order': 6,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Nấm Microdochium oryzae. Nấm lây qua hạt giống và tàn dư cây trồng; bào tử '
                      'phát tán nhờ mưa gió và xâm nhập qua mép lá hoặc chóp lá.'},
             {'title': 'Mức độ ảnh hưởng',
              'text': 'Bệnh thường xuất hiện muộn, từ giai đoạn làm đòng đến chín, nhiều hơn ở '
                      'ruộng thừa đạm. Thiệt hại thường nhẹ đến trung bình nhưng có thể nặng trên '
                      'giống nhiễm.'},
             {'title': 'Dễ nhầm với',
              'text': 'Bạc lá do vi khuẩn. Bạc lá có vết úng nước màu xanh đậm lúc đầu và mép lượn '
                      'sóng; bệnh cháy bìa lá (Leaf Scald) có các dải đồng tâm nâu nhạt xen nâu '
                      'sẫm.'},
             {'title': 'Lưu ý quản lý',
              'text': 'Kiểm soát lượng đạm, giữ ruộng thông thoáng và vệ sinh tàn dư sau vụ là các '
                      'biện pháp quan trọng.'},
             {'title': 'Vì sao chóp lá luôn là điểm khởi phát đầu tiên?',
              'text': 'Chóp lá lúa là nơi tiết ra các giọt nước thủy khổng vào ban đêm (hiện tượng '
                      'ứ giọt) giữ ẩm rất lâu, đồng thời cũng là nơi dễ bị tước rách nhất khi gió '
                      'thổi các lá quệt vào nhau. Nấm Microdochium oryzae tận dụng đúng giọt nước '
                      'và vết xước ở chóp lá để xâm nhập.'},
             {'title': 'Ý nghĩa cực kỳ quan trọng của việc phân biệt với Bạc lá',
              'text': 'Ngoài đồng ruộng, nông dân rất dễ nhầm bệnh cháy bìa lá do nấm (Leaf Scald) '
                      'với bệnh bạc lá do vi khuẩn (BLB). Nếu nhầm lẫn và phun sai nhóm thuốc (lấy '
                      'thuốc vi khuẩn phun cho nấm hoặc ngược lại), chi phí tăng cao mà vết bệnh '
                      'vẫn tiếp tục cháy lan hết lá đòng.'}],
  'causes': ['Do nấm Microdochium oryzae (Rhynchosporium oryzae) gây ra.',
             'Nấm lưu tồn trong hạt giống và tàn dư cây bệnh, bào tử lây lan nhờ nước mưa bắn và '
             'gió.',
             'Xâm nhập chủ yếu qua chóp lá, mép lá hoặc các vết rách cơ học khi bộ lá cọ xát vào '
             'nhau.',
             'Mật độ gieo sạ quá dày và bón nhiều phân đạm ở giai đoạn cuối làm tiểu khí hậu ruộng '
             'ẩm ướt, thúc đẩy nấm phát triển.'],
  'symptoms': ['Vết bệnh từ chóp hoặc mép lá lan vào, tạo các vệt gợn sóng xen kẽ nâu nhạt và nâu '
               'sẫm.',
               'Lá khô dần từ chóp, giống bị cháy nắng.',
               'Bệnh nặng làm lá khô nhiều, giảm quang hợp.',
               'Khởi đầu ở chóp lá bằng vết úng mờ màu ô-liu, sau mở rộng thành hình thoi lớn hoặc '
               'mảng chóp với các đường viền gợn sóng đồng tâm nâu đậm – nâu sáng xen kẽ.',
               'Khi trời nắng khô, vùng bệnh bạc trắng xám giòn dễ rách tước ở ngọn lá, ranh giới '
               'tiếp giáp mô xanh vẫn giữ một đường viền nâu sẫm kèm quầng vàng.'],
  'conditions': ['Bón thừa đạm, sạ cấy dày, ruộng ẩm.',
                 'Nguồn bệnh tồn tại trong tàn dư cây trồng và hạt giống.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Dùng hạt giống sạch; xử lý hạt giống.',
                          'Dọn sạch rơm rạ, cỏ dại trước khi gieo.'],
              'treat': ['Chưa cần dùng thuốc nếu mạ chưa có triệu chứng.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Bón phân cân đối, không bón thừa đạm; giữ mật độ vừa phải.',
                          'Giữ ruộng thông thoáng.'],
              'treat': ['Khi mới phát hiện: ngưng bón đạm, theo dõi sát và phun thuốc trừ nấm nếu '
                        'bệnh lan nhanh theo khuyến cáo.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Duy trì dinh dưỡng cân đối, tránh để lá bị tổn thương và ẩm kéo dài.'],
              'treat': ['Phun thuốc trừ nấm theo hướng dẫn khi bệnh nặng, đặc biệt trên lá đòng.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Thu gom, xử lý rơm rạ; cày vùi gốc rạ sau thu hoạch.'],
              'treat': ['Không cần xử lý thêm; thu hoạch đúng thời điểm.']}],
  'images': [{'src': '/diseases/leaf-scald/leaf-scald-demo-1.jpg',
              'caption': 'Vết cháy từ chóp và mép lá tạo các dải gợn sóng nâu nhạt xen nâu sẫm'},
             {'src': '/diseases/leaf-scald/leaf-scald-demo-2.jpg',
              'caption': 'Hoa văn vân mây đồng tâm như vảy cá đặc trưng của bệnh cháy bìa lá'},
             {'src': '/diseases/leaf-scald/leaf-scald-demo-3.jpg',
              'caption': 'Vùng chóp lá khô cháy lan dần xuống phiến lá lúa'},
             {'src': '/diseases/leaf-scald/leaf-scald-demo-4.jpg',
              'caption': 'Cận cảnh ranh giới dải màu nâu sẫm và nâu nhạt trên lá bệnh'},
             {'src': '/diseases/leaf-scald/leaf-scald-demo-5.jpg',
              'caption': 'Triệu chứng cháy bìa lá do nấm Microdochium oryzae ngoài đồng'},
             {'src': '/diseases/leaf-scald/leaf-scald-demo-6.jpg',
              'caption': 'Phiến lá lúa khô cháy từ ngọn làm giảm diện tích quang hợp'}],
  'meta': {'pathogen_type': 'Nấm túi (Microdochium oryzae)',
           'severity': 'Trung bình – Cao (Nặng ở ruộng sạ dày, thừa đạm giai đoạn muộn)',
           'severity_tone': 'moderate',
           'yield_loss': '10% – 30% (giảm diện tích quang hợp của lá đòng và lá công năng)',
           'affected_parts': 'Chóp lá (ngọn lá), rìa mép phiến lá trưởng thành và đôi khi vỏ hạt',
           'peak_stage': 'Đứng cái – Làm đòng đến Trổ chín (mưa dầm, gió cọ xát lá)',
           'transmission': 'Hạt giống nhiễm nấm, tàn dư rơm rạ và bào tử bắn lan theo giọt mưa, '
                           'sương gió',
           'weather_trigger': 'Thời tiết mát ẩm (22–28°C), mưa phùn hoặc mưa rào xen kẽ, sương đêm '
                              'đọng lâu ở chóp lá',
           'economic_threshold': 'Theo dõi khi lúa khép tán và đón đòng: nếu ruộng bón nhiều đạm '
                                 'và có trên 10–15% số lá tầng trên xuất hiện vết vân mây lan '
                                 'nhanh từ chóp lá xuống thì cần can thiệp thuốc trừ nấm để giữ '
                                 'xanh bộ lá đòng.',
           'active_ingredients': ['Propiconazole / Difenoconazole (nội hấp mạnh, chặn đứng vết '
                                  'loang vân mây)',
                                  'Carbendazim / Thiophanate-methyl / Benomyl (nhóm Benzimidazole '
                                  'đặc hiệu với nấm Microdochium)',
                                  'Azoxystrobin + Propiconazole (vừa trị cháy bìa lá vừa bảo vệ lá '
                                  'đòng xanh bền)',
                                  'Mancozeb / Iprodione (phun phòng bảo vệ bề mặt vết thương lá '
                                  'sau mưa gió)'],
           'ipm_nutrition': 'Tránh tuyệt đối bón thúc đạm muộn hoặc phun phân qua lá giàu đạm giai '
                            'đoạn làm đòng. Xử lý ngâm ủ hạt giống kỹ trước khi gieo và giữ mật độ '
                            'sạ vừa phải để hạn chế các chóp lá va quệt gây xước cơ giới khi có '
                            'gió.',
           'scouting_tips': ['Đưa phiến lá lên ngang tầm mắt nhìn kỹ phần chóp lá hoặc rìa lá bị '
                             'khô: dấu hiệu nhận diện độc nhất của Leaf Scald là các vòng cung gợn '
                             'sóng đồng tâm xen kẽ dải màu nâu sẫm và nâu xám nhạt trông như "vân '
                             'gỗ" hoặc "vảy cá".',
                             'Kiểm tra buổi sáng sớm sẽ KHÔNG thấy giọt dịch vi khuẩn tròn màu '
                             'vàng đục (điểm khác biệt cốt lõi so với bệnh bạc lá vi khuẩn).',
                             'Ở giai đoạn già, cả vùng chóp lá chuyển màu trắng xám khô giòn như '
                             'bị dội nước sôi ("scald").',
                             'Khi chụp ảnh gửi AI: chụp cận cảnh phần ranh giới có các vân vòng '
                             'cung nâu sẫm – nâu nhạt nối tiếp nhau.'],
           'differential': [{'compare_slug': 'bacterial-leaf-blight',
                             'compare_name': 'Bệnh bạc lá / Cháy lá vi khuẩn (BLB)',
                             'this_trait': 'Có các dải gợn sóng đồng tâm nâu sẫm xen nâu nhạt (vân '
                                           'mây/vảy cá), do nấm nên trị bằng thuốc nấm.',
                             'other_trait': 'Vết cháy chạy dọc mép lá ranh giới lượn sóng, có vết '
                                            'úng nước xanh đậm và giọt khuẩn dịch vàng, trị bằng '
                                            'thuốc vi khuẩn.'},
                            {'compare_slug': 'sheath-blight',
                             'compare_name': 'Bệnh khô vằn (Sheath Blight)',
                             'this_trait': 'Khởi phát từ chóp nhọn hoặc rìa lá tầng trên lan ngược '
                                           'xuống phiến lá.',
                             'other_trait': 'Khởi phát từ bẹ gốc sát mặt nước lan từ dưới gốc lên '
                                            'trên.'}]}},
 {'key': 'False Smut',
  'slug': 'false-smut',
  'icon': '🟡',
  'name_vi': 'Bệnh than vàng (Lúa lép)',
  'scientific': 'Ustilaginoidea virens (nấm)',
  'summary': 'Bệnh xuất hiện ở giai đoạn trổ – chín, khi gặp mưa và ẩm độ cao. Một số hạt biến '
             'thành khối bào tử, làm giảm năng suất và chất lượng.',
  'short_cause': 'Nấm Ustilaginoidea virens',
  'short_symptoms': 'Các hạt lúa biến thành khối phấn hình cầu màu vàng cam, sau chuyển sang màu '
                    'xanh lục sẫm hoặc đen xốp.',
  'short_treatment': 'Phun phòng khi lúa sắp trổ lác đác và sau khi trổ đều bằng các thuốc gốc '
                     'đồng, Hexaconazole hoặc Propiconazole.',
  'show_on_home': True,
  'display_order': 7,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Nấm Ustilaginoidea virens xâm nhiễm vào hoa lúa trong giai đoạn đòng già '
                      'đến trổ. Hạch nấm tồn tại trong đất và rơm rạ, là nguồn bệnh cho vụ sau.'},
             {'title': 'Mức độ ảnh hưởng',
              'text': 'Thường chỉ một số hạt trên bông bị bệnh, nhưng bệnh làm giảm năng suất và '
                      'chất lượng hạt. Khối bào tử có thể chứa độc tố nấm, không nên để gia súc ăn '
                      'hoặc trộn lẫn vào thóc.'},
             {'title': 'Dễ nhầm với',
              'text': 'Hạt lem lép do các nấm khác. Than vàng tạo khối bào tử lớn hơn hạt lúa, màu '
                      'vàng cam rồi chuyển xanh lục sẫm hoặc đen.'},
             {'title': 'Lưu ý quản lý',
              'text': 'Thời điểm xử lý rất hẹp (trước và trong lúc trổ) nên cần theo dõi thời '
                      'tiết. Khi đã thấy khối bào tử thì phun thuốc không còn hiệu quả cho bông '
                      'đó.'},
             {'title': 'Hiểu đúng quan niệm dân gian "Hoa cúc báo hiệu được mùa"',
              'text': 'Trước đây dân gian gọi bệnh than vàng là "bệnh hoa cúc" vì bệnh thường xuất '
                      'hiện vào những vụ thời tiết mưa thuận gió hòa, lúa tốt bội thu. Tuy nhiên '
                      'trên các giống lúa lai và lúa thuần thâm canh đạm cao hiện nay, nấm có thể '
                      'gây hại hàng chục hạt trên một bông và sinh độc tố ustiloxin gây độc nếu '
                      'lẫn nhiều vào thức ăn chăn nuôi.'},
             {'title': 'Cơ chế xâm nhiễm "ẩn mình" giai đoạn đòng trổ',
              'text': 'Nấm không lây từ hạt bệnh sang hạt khỏe lúc lúa đã chín, mà xâm nhập từ '
                      'giai đoạn đòng già (qua khe hở chóp bẹ lá đòng) hoặc lúc hoa lúa mở vỏ trấu '
                      'thụ phấn. Vì vậy mọi biện pháp phun thuốc phải thực hiện TRƯỚC khi lúa trổ '
                      'thoát hoàn toàn.'}],
  'causes': ['Do nấm Ustilaginoidea virens (Villosiclava virens) gây ra.',
             'Hạch nấm và bào tử hậu tồn tại trong đất và rơm rạ qua mùa vụ, sau đó nảy mầm phát '
             'tán bào tử lên tầng bông.',
             'Nấm xâm nhập trực tiếp vào bầu nhụy của hoa lúa trong giai đoạn đòng già đến khi lúa '
             'trổ phơi màu.',
             'Thời tiết mưa phùn, ẩm độ cao kết hợp với ruộng bón dư đạm ở giai đoạn đón đòng kích '
             'thích nấm bùng phát thành khối bào tử.'],
  'symptoms': ['Một số hạt trên bông biến thành khối tròn như quả bóng nhỏ, ban đầu màu vàng cam.',
               'Sau đó khối bào tử chuyển xanh lục sẫm hoặc đen xốp.',
               'Thường chỉ một vài hạt trên bông bị bệnh; thấy rõ khi lúa vào chắc.',
               'Ban đầu khối sợi nấm màu trắng lộ ra giữa hai mảnh vỏ trấu (trấu lớn và trấu nhỏ), '
               'sau phát triển trùm kín cả hạt thành viên cầu đường kính 5–12 mm.',
               'Lớp màng mỏng bên ngoài viên nấm vàng cam khi vỡ ra giải phóng lớp bụi bào tử mịn '
               'màu vàng cam hoặc xanh lục đen bám sang các hạt xung quanh.'],
  'conditions': ['Mưa nhiều, ẩm độ cao, trời âm u vào thời gian trổ bông.',
                 'Bón thừa đạm; sạ cấy dày; ruộng rậm rạp.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Xử lý giống, chọn giống ít nhiễm.',
                          'Vệ sinh đồng ruộng, vùi gốc rạ của vụ trước.'],
              'treat': ['Chưa có triệu chứng ở giai đoạn này; tập trung phòng ngừa.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Bón phân cân đối, hạn chế bón thừa đạm.',
                          'Điều chỉnh lịch gieo sạ để thời điểm trổ tránh mùa mưa kéo dài khi có '
                          'thể.'],
              'treat': ['Theo dõi ruộng, loại bỏ cỏ dại quanh bờ.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Đây là thời điểm then chốt: cân nhắc phun phòng trước khi trổ (giai '
                          'đoạn đòng già) và khi trổ rải rác nếu thời tiết mưa ẩm.'],
              'treat': ['Phun thuốc phòng trừ theo hướng dẫn của cán bộ BVTV, chú ý thời điểm phun '
                        'và điều kiện thời tiết.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Cắt bỏ bông có khối bào tử và tiêu hủy, không vứt lại ruộng.',
                          'Xử lý rơm rạ để giảm nguồn bào tử vụ sau.'],
              'treat': ['Phun thuốc giai đoạn này ít hiệu quả; ưu tiên loại bỏ bông bệnh và thu '
                        'hoạch kịp thời.']}],
  'images': [{'src': '/diseases/false-smut/false-smut-demo-1.jpg',
              'caption': 'Hạt lúa trên bông biến dạng thành khối bào tử tròn màu vàng cam'},
             {'src': '/diseases/false-smut/false-smut-demo-2.jpg',
              'caption': 'Khối nấm than vàng phồng to bao phủ hạt lúa giai đoạn trổ – chín'},
             {'src': '/diseases/false-smut/false-smut-demo-3.jpg',
              'caption': 'Các viên bào tử chuyển dần từ vàng cam sang xanh lục sẫm và đen xốp'},
             {'src': '/diseases/false-smut/false-smut-demo-4.jpg',
              'caption': 'Cận cảnh khối phấn bào tử nấm Ustilaginoidea virens trên gié lúa'},
             {'src': '/diseases/false-smut/false-smut-demo-5.jpg',
              'caption': 'Bông lúa xuất hiện rải rác các hạt nhiễm bệnh than vàng ngoài đồng'},
             {'src': '/diseases/false-smut/false-smut-demo-6.jpg',
              'caption': 'Biểu hiện đặc trưng của bệnh than vàng (hoa cúc) trên bông lúa chín'}],
  'meta': {'pathogen_type': 'Nấm túi gây hại hoa lúa (Ustilaginoidea virens)',
           'severity': 'Trung bình – Cao (Ảnh hưởng chất lượng hạt & độc tố nấm)',
           'severity_tone': 'warning',
           'yield_loss': '5% – 25% năng suất, giảm mạnh phẩm chất thương phẩm do bụi bào tử đen '
                         'bám bẩn thóc',
           'affected_parts': 'Chỉ biểu hiện trực tiếp trên hạt lúa của bông đang vào chắc – chín',
           'peak_stage': 'Xâm nhiễm lúc Đòng già (trước trổ 5–7 ngày) đến Phơi màu; biểu hiện rõ '
                         'lúc Chín sữa – Chín sáp',
           'transmission': 'Bào tử phát tán từ hạch nấm dưới đất theo gió, mưa bay lên nhiễm vào '
                           'bầu nhụy hoa lúa lúc trổ',
           'weather_trigger': 'Mưa phùn, mưa dầm, trời âm u ít nắng, ẩm độ > 90% và nhiệt độ '
                              '25–30°C đúng vào tuần lễ lúa trổ bông',
           'economic_threshold': 'Bệnh CHỈ phòng được trước khi biểu hiện! Bắt buộc phun phòng ở '
                                 'thời điểm vàng: Lần 1 khi lúa làm đòng già chuẩn bị trổ (trước '
                                 'trổ 5–7 ngày) và Lần 2 khi lúa trổ đều nếu dự báo thời tiết có '
                                 'mưa ẩm hoặc ruộng vụ trước từng có bệnh.',
           'active_ingredients': ['Propiconazole / Hexaconazole / Tebuconazole (nhóm Triazole chặn '
                                  'nấm xâm nhiễm vào bầu hoa cực nhạy)',
                                  'Azoxystrobin + Propiconazole / Trifloxystrobin + Tebuconazole '
                                  '(bảo vệ kép cả than vàng, đạo ôn cổ bông và lem lép hạt)',
                                  'Copper Oxychloride / Copper Hydroxide (chỉ dùng phun phòng giai '
                                  'đoạn trước khi trổ phơi màu)'],
           'ipm_nutrition': 'Không bón đạm đón đòng quá nặng hoặc quá muộn (dư đạm làm vỏ trấu mở '
                            'lâu khi phơi màu và kéo dài thời gian trổ, tăng gấp đôi cơ hội bào tử '
                            'nấm chui vào hoa). Lựa chọn giống lúa có thời gian trổ tập trung và '
                            'vỏ trấu khép kín nhanh.',
           'scouting_tips': ['Quan sát tầng bông giai đoạn lúa uốn câu – vào chắc: tìm các hạt '
                             'phình to gấp 2–3 lần hạt lúa bình thường, phá vỡ vỏ trấu lộ ra khối '
                             'cầu mịn như nhung.',
                             'Theo dõi sự đổi màu của viên nấm theo tuổi: Lúc non màu trắng ngà -> '
                             'chuyển vàng tươi / vàng cam rực rỡ -> khi già chuyển xanh ô-liu sẫm '
                             'đến đen xốp dễ tung bụi phấn.',
                             'Lưu ý: Khi mắt thường đã nhìn thấy cục than vàng trên bông thì hạt '
                             'đó đã hỏng hoàn toàn; tuyệt đối không phun thuốc tràn lan lúc lúa '
                             'sắp gặt mà nên cắt gom các bông bị nặng đem tiêu hủy.',
                             'Khi chụp ảnh gửi AI: chụp cận cảnh gié lúa có viên bào tử vàng '
                             'cam/xanh đen để AI khoanh vùng chính xác.'],
           'differential': [{'compare_slug': 'brown-spot',
                             'compare_name': 'Hạt lem lép do nấm Đốm nâu (Brown Spot)',
                             'this_trait': 'Hạt lúa biến dạng phình to thành cục phấn tròn như hoa '
                                           'cúc màu vàng cam hoặc xanh đen lớn hơn vỏ trấu.',
                             'other_trait': 'Hạt vẫn giữ nguyên hình dạng hạt thóc bình thường '
                                            'nhưng vỏ trấu có vết đốm nâu đen.'},
                            {'compare_slug': 'blast',
                             'compare_name': 'Đạo ôn cổ bông / cổ gié (Blast)',
                             'this_trait': 'Chỉ một số hạt lẻ tẻ trên bông phồng thành cục bào tử, '
                                           'các hạt còn lại trên bông vẫn mẩy nặng.',
                             'other_trait': 'Cổ bông thâm gãy làm toàn bộ các hạt phía trên cổ '
                                            'bông bị lép trắng đồng loạt.'}]}},
 {'key': 'Bakanae Disease',
  'slug': 'bakanae-disease',
  'icon': '🌱',
  'name_vi': 'Bệnh lúa von',
  'scientific': 'Fusarium fujikuroi (nấm)',
  'summary': 'Bệnh lan truyền chủ yếu qua hạt giống. Cây bị bệnh vươn cao bất thường, mảnh khẳng '
             'khiu, thường chết trước khi trổ.',
  'short_cause': 'Nấm Fusarium fujikuroi (Gibberella fujikuroi)',
  'short_symptoms': 'Cây vươn cao bất thường, thân cây ốm yếu, màu xanh nhạt hoặc vàng nhạt, rễ '
                    'bất định mọc ở các đốt trên.',
  'short_treatment': 'Xử lý giống trước khi gieo sạ bằng thuốc trừ nấm (Carbendazim, Thiram), nhổ '
                     'bỏ cây bệnh tiêu hủy.',
  'show_on_home': True,
  'display_order': 8,
  'detail': [{'title': 'Tác nhân và cách lây lan',
              'text': 'Nấm Fusarium fujikuroi mang trên vỏ hạt hoặc trong hạt giống. Nấm sinh ra '
                      'chất kích thích tăng trưởng làm cây vươn cao bất thường. Bào tử từ cây bệnh '
                      'có thể phát tán theo gió và nước, nhiễm vào hoa và hạt trong thời kỳ trổ.'},
             {'title': 'Mức độ ảnh hưởng',
              'text': 'Cây bệnh nặng thường chết trước khi trổ hoặc cho bông lép. Nếu liên tục '
                      'dùng giống từ ruộng nhiễm, tỉ lệ cây bệnh có thể tăng dần qua các vụ.'},
             {'title': 'Dễ nhầm với',
              'text': 'Cây vươn do sạ quá dày, thiếu sáng hoặc lẫn lúa cỏ. Dấu hiệu đặc trưng của '
                      'lúa von là rễ bất định mọc ở các đốt gốc và có thể có lớp nấm trắng hồng ở '
                      'gốc thân.'},
             {'title': 'Lưu ý quản lý',
              'text': 'Xử lý hạt giống trước khi gieo là biện pháp hiệu quả nhất. Khi cây đã bị '
                      'bệnh thì rất khó cứu, nên nhổ bỏ sớm để hạn chế lây lan.'},
             {'title': 'Cơ chế sinh học thú vị: Nấm tiết hormone tăng trưởng Gibberellin',
              'text': 'Tên gọi "Bakanae" (tiếng Nhật nghĩa là "cây mạ ngốc nghếch") chính là nơi '
                      'các nhà khoa học lần đầu tiên phát hiện ra hormone thực vật Gibberellin '
                      '(GA3). Nấm Fusarium fujikuroi tiết ra lượng lớn axit gibberellic kích thích '
                      'tế bào lóng thân lúa giãn dài quá mức khiến cây cao vọt nhưng kiệt quệ dinh '
                      'dưỡng rồi chết rũ.'},
             {'title': 'Vì sao phun thuốc trên đồng ít hiệu quả khi cây đã vươn cao?',
              'text': 'Khi cây lúa đã biểu hiện triệu chứng cao vọt vàng nhạt, hệ sợi nấm đã nằm '
                      'sâu bên trong bó mạch dẫn từ cổ rễ lên đốt thân và phá hủy cấu trúc sinh lý '
                      'của cây. Không loại thuốc nào làm cây thấp trở lại hay cho bông bình thường '
                      'được — xử lý hạt giống đầu vụ và nhổ bỏ sớm là giải pháp kinh tế duy '
                      'nhất.'}],
  'causes': ['Do nấm Fusarium fujikuroi (giai đoạn hữu tính: Gibberella fujikuroi) gây ra.',
             'Nấm bám trên vỏ trấu hoặc ẩn trong phôi hạt giống từ vụ trước chưa được xử lý.',
             'Trong quá trình xâm nhiễm, nấm tiết ra hormone gibberellin làm thân lúa vươn dài bất '
             'thường và yếu ớt.',
             'Bào tử nấm từ cây bệnh phát tán theo gió và nước tưới, lây nhiễm vào hoa lúa giai '
             'đoạn trổ bông.'],
  'symptoms': ['Cây vươn cao hơn hẳn cây khỏe, thân mảnh, lá xanh nhạt đến vàng.',
               'Rễ bất định mọc ở các đốt gốc.',
               'Ở mạ: cây mạ bị thối hoặc chết; cây sống sót thường không có bông hoặc bông lép.',
               'Gốc thân có thể phủ lớp nấm màu trắng hồng.',
               'Góc đính lá với thân mở rộng hơn bình thường khiến lá rủ ngang, bản lá hẹp dài màu '
               'vàng nhạt đồng đều từ gốc tới ngọn.',
               'Khi cây bệnh chết khô trên đồng, bề mặt bẹ và đốt gốc phủ đầy lớp phấn bào tử màu '
               'trắng hồng hoặc tím nhạt phát tán mạnh theo gió.'],
  'conditions': ['Dùng hạt giống nhiễm bệnh, không xử lý giống.',
                 'Nhiệt độ ấm, đất ẩm; bệnh có thể lây từ cây bệnh sang cây lân cận qua bào tử.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Chọn giống từ ruộng sạch bệnh; xử lý hạt giống bằng thuốc xử lý hạt '
                          'hoặc phương pháp ngâm ủ phù hợp trước khi gieo.',
                          'Không dùng lại hạt giống của ruộng đã có bệnh.'],
              'treat': ['Nhổ bỏ cây vươn cao bất thường ngay khi phát hiện và tiêu hủy, không vứt '
                        'ra bờ ruộng.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Kiểm tra ruộng thường xuyên để phát hiện sớm cây vươn.',
                          'Giữ vệ sinh đồng ruộng, hạn chế lây từ cây bệnh sang cây khỏe.'],
              'treat': ['Nhổ bỏ cây bệnh, đặt vào túi và tiêu hủy.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Tránh để cây bệnh sống sót đến trổ vì bào tử phát tán và nhiễm vào '
                          'hạt.'],
              'treat': ['Loại bỏ cây bệnh còn sót; không giữ hạt giống từ ruộng này.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Không lấy giống từ ruộng đã nhiễm.',
                          'Xử lý rơm rạ, gốc rạ để giảm nguồn bệnh vụ sau.'],
              'treat': ['Không có biện pháp chữa hiệu quả ở giai đoạn này; trọng tâm là phòng cho '
                        'vụ sau bằng giống sạch.']}],
  'images': [{'src': '/diseases/bakanae-disease/bakanae-disease-demo-1.jpg',
              'caption': 'Cây lúa nhiễm bệnh lúa von vươn cao khẳng khiu, lá chuyển vàng nhạt'},
             {'src': '/diseases/bakanae-disease/bakanae-disease-demo-2.jpg',
              'caption': 'Dảnh lúa vống cao bất thường và ốm yếu nổi bật giữa ruộng lúa'},
             {'src': '/diseases/bakanae-disease/bakanae-disease-demo-3.jpg',
              'caption': 'Triệu chứng thân lá mảnh, màu xanh vàng nhạt do nấm Fusarium fujikuroi'},
             {'src': '/diseases/bakanae-disease/bakanae-disease-demo-4.jpg',
              'caption': 'Bụi lúa có cây bệnh vươn lóng dài vượt hẳn tán lúa khỏe xung quanh'},
             {'src': '/diseases/bakanae-disease/bakanae-disease-demo-5.jpg',
              'caption': 'Biểu hiện cây mạ và lúa đẻ nhánh suy yếu, héo rũ do bệnh lúa von'},
             {'src': '/diseases/bakanae-disease/bakanae-disease-demo-6.jpg',
              'caption': 'Quan sát thực địa khóm lúa bị bệnh lúa von trên đồng ruộng'}],
  'meta': {'pathogen_type': 'Nấm túi truyền qua hạt giống (Fusarium fujikuroi)',
           'severity': 'Trung bình – Cao (Nguy hiểm ở vùng không xử lý hạt giống)',
           'severity_tone': 'warning',
           'yield_loss': '10% – 40% (cây bệnh chết lụi hoàn toàn trước trổ hoặc cho bông lép '
                         'trắng)',
           'affected_parts': 'Hạt giống, mầm mạ, cổ rễ, đốt gốc và toàn bộ chiều cao thân cây lúa',
           'peak_stage': 'Giai đoạn Mạ (7–20 NSS) đến Đẻ nhánh – Đứng cái',
           'transmission': 'Chủ yếu qua hạt giống mang nấm từ vụ trước; bào tử từ thân cây bệnh '
                           'chết bay theo gió nhiễm vào hoa lúa vụ sau',
           'weather_trigger': 'Nhiệt độ ấm nóng 28–35°C trong quá trình ngâm ủ giống và giai đoạn '
                              'mạ trên nền đất ẩm hoặc cạn nước',
           'economic_threshold': 'Phòng bệnh từ khâu xử lý hạt giống đạt hiệu quả trên 90%! Ngoài '
                                 'đồng ruộng: ngay khi phát hiện bất kỳ dảnh lúa nào vươn cao vọt '
                                 'vàng nhạt hơn mặt ruộng, phải nhổ bỏ trọn gốc đem ra khỏi ruộng '
                                 'tiêu hủy trước khi thân cây mọc lớp mốc hồng phát tán bào tử.',
           'active_ingredients': ['Prochloraz / Ipconazole / Fludioxonil (nhóm xử lý ngâm ủ hạt '
                                  'giống hiệu quả triệt để nhất)',
                                  'Carbendazim + Thiram (xử lý áo hạt hoặc pha nước ngâm giống '
                                  'diệt nấm vỏ trấu)',
                                  'Tebuconazole / Difenoconazole (xử lý giống và hạn chế bào tử '
                                  'thứ cấp)'],
           'ipm_nutrition': 'Loại bỏ hạt lửng lép trước khi ngâm giống bằng nước muối 10–15% (hạt '
                            'mang nấm lúa von thường nhẹ, nổi lên mặt nước), sau đó rửa sạch và '
                            'ngâm trong dung dịch thuốc xử lý hạt giống đúng nồng độ 24–36 giờ. '
                            'Tuyệt đối không lấy thóc ở ruộng đã bị lúa von để làm giống vụ sau.',
           'scouting_tips': ['Đứng ở bờ ruộng nhìn lướt ngang mặt tán lúa giai đoạn mạ và đẻ '
                             'nhánh: các dảnh bị lúa von vươn cao vọt vượt hẳn lên trên mặt ruộng '
                             'từ 1.5 đến 2 lần chiều cao cây bình thường, phiến lá hẹp mỏng màu '
                             'vàng lục nhạt ("cây lúa đực").',
                             'Nhổ cây vươn cao lên kiểm tra các đốt thân sát gốc: sẽ thấy chùm rễ '
                             'bất định mọc tua tủa ngược ra từ các đốt thân thứ 1, thứ 2 trên mặt '
                             'bùn.',
                             'Bóc nhẹ bẹ gốc cây bệnh sắp chết sẽ thấy lớp tơ nấm mịn màu trắng '
                             'phớt hồng hoặc hồng cam (bào tử nấm Fusarium) cùng phần cổ rễ thâm '
                             'thối.',
                             'Nhổ cây bệnh phải nhẹ tay cho vào bao kín đem tiêu hủy, tránh giũ '
                             'mạnh làm tung bụi bào tử hồng sang khóm bên cạnh.'],
           'differential': [{'compare_slug': 'healthy',
                             'compare_name': 'Lúa lẫn giống khác / Lúa cỏ (Weedy Rice)',
                             'this_trait': 'Thân mảnh yếu ớt, màu vàng xanh nhạt, đốt gốc mọc rễ '
                                           'bất định và có mốc trắng hồng, thường héo chết trước '
                                           'trổ.',
                             'other_trait': 'Cây lúa cỏ cũng cao hơn lúa thường nhưng thân cứng '
                                            'khỏe, lá xanh đậm hoặc thô nhám, đẻ nhánh mạnh và trổ '
                                            'bông sớm hạt dễ rụng.'},
                            {'compare_slug': 'sheath-blight',
                             'compare_name': 'Bệnh khô vằn làm thối bẹ gốc (Sheath Blight)',
                             'this_trait': 'Cây vươn lóng cao vọt bất thường do hormone '
                                           'Gibberellin của nấm, gốc phủ phấn nấm trắng hồng.',
                             'other_trait': 'Chiều cao cây bình thường, bẹ gốc có vết loang vằn da '
                                            'hổ và hạch nấm tròn màu nâu.'}]}},
 {'key': 'Healthy',
  'slug': 'healthy',
  'icon': '🌾',
  'name_vi': 'Lúa khỏe mạnh',
  'scientific': 'Không phát hiện mầm bệnh trên ảnh/mô tả',
  'summary': 'Lá xanh đồng đều, không có đốm hay vết cháy rõ rệt. Kết quả này chỉ dựa trên ảnh và '
             'mô tả được cung cấp, bạn vẫn nên theo dõi ruộng định kỳ.',
  'short_cause': 'Không phát hiện mầm bệnh gây hại',
  'short_symptoms': 'Lá có màu xanh tự nhiên, đồng đều, không xuất hiện các đốm hay tổn thương mô '
                    'lá.',
  'short_treatment': 'Duy trì chế độ dinh dưỡng cân đối và theo dõi định kỳ để phòng ngừa sâu '
                     'bệnh.',
  'show_on_home': False,
  'display_order': 9,
  'detail': [{'title': 'Ý nghĩa của kết quả',
              'text': 'Hệ thống không thấy dấu hiệu bệnh rõ rệt trên ảnh hoặc mô tả được cung cấp. '
                      'Đây chưa phải là bảo đảm ruộng hoàn toàn không có bệnh.'},
             {'title': 'Giới hạn',
              'text': 'Ảnh chụp xa, mờ, thiếu sáng hoặc bệnh ở giai đoạn rất sớm có thể không được '
                      'nhận ra. Mô hình cũng chủ yếu nhận diện bệnh trên phiến lá.'},
             {'title': 'Nên làm tiếp',
              'text': 'Theo dõi ruộng định kỳ, đặc biệt sau mưa bão và giai đoạn trước trổ. Nếu '
                      'nghi ngờ, chụp lại cận cảnh vết nghi bệnh và nhập thêm mô tả triệu chứng.'},
             {'title': 'Tiêu chuẩn nhận biết bộ lá lúa khỏe mạnh tối ưu năng suất',
              'text': 'Một ruộng lúa khỏe không phải là ruộng có màu lá xanh đen rậm rạp (vốn rất '
                      'mẫn cảm với đạo ôn, khô vằn và bạc lá), mà là bộ lá đứng gọn gàng để ánh '
                      'sáng lọt xuống tới gốc, màu xanh vàng chanh vừa phải (tương ứng thang 3–4 '
                      'bảng so màu lá LCC), phiến lá dày cứng và khô sương nhanh vào buổi sáng.'},
             {'title': 'Bảo vệ hệ sinh thái thiên địch trên ruộng lúa khỏe',
              'text': 'Trên ruộng lúa sạch bệnh không lạm dụng thuốc hóa học sớm (trong 40 ngày '
                      'đầu sau sạ), quần thể thiên địch có ích sẽ phát triển cân bằng tự nhiên, '
                      'giúp kìm hãm sâu cuốn lá, rầy nâu và giảm vết thương cơ giới cho nấm khuẩn '
                      'xâm nhập.'}],
  'causes': ['Cây lúa không bị vi sinh vật gây hại (nấm, vi khuẩn, virus) tấn công.',
             'Chế độ dinh dưỡng N-P-K cân đối và quản lý nguồn nước phù hợp giúp mô lá dày, khỏe '
             'mạnh.'],
  'symptoms': ['Lá xanh tự nhiên, không xuất hiện đốm hay vết úng nước.',
               'Cây sinh trưởng đều, không vươn bất thường.',
               'Phiến lá phẳng thẳng, gân lá nổi rõ, mép lá và chóp lá nguyên vẹn không bị táp '
               'cháy hay úng nước.',
               'Bẹ lá gốc sạch, ôm chặt lấy thân; bộ rễ mới mọc có màu trắng ngà hoặc vàng sáng '
               'giàu lông hút.'],
  'conditions': ['Chăm sóc cân đối, giữ vệ sinh đồng ruộng giúp hạn chế bệnh.'],
  'stages': [{'name': 'Giai đoạn mạ',
              'prevent': ['Chọn giống tốt, xử lý hạt giống; chuẩn bị đất kỹ.'],
              'treat': ['Không cần điều trị; theo dõi định kỳ.']},
             {'name': 'Đẻ nhánh',
              'prevent': ['Bón phân cân đối, quản lý nước hợp lý, giữ mật độ vừa phải.'],
              'treat': ['Không cần điều trị; kiểm tra ruộng 2–3 ngày/lần, nhất là sau mưa.']},
             {'name': 'Làm đòng – trổ bông',
              'prevent': ['Theo dõi thời tiết và sâu bệnh, đặc biệt đạo ôn cổ bông và than vàng '
                          'khi trời ẩm.'],
              'treat': ['Chỉ xử lý khi thấy triệu chứng; hỏi cán bộ BVTV khi chưa chắc chắn.']},
             {'name': 'Chín – thu hoạch',
              'prevent': ['Thu hoạch đúng lúc; xử lý rơm rạ và gốc rạ sau vụ.'],
              'treat': ['Không cần điều trị.']}],
  'images': [{'src': '/diseases/healthy/healthy-demo-1.jpg',
              'caption': 'Phiến lá lúa khỏe mạnh xanh mướt, đồng đều không có vết tổn thương'},
             {'src': '/diseases/healthy/healthy-demo-2.jpg',
              'caption': 'Bề mặt lá lúa sạch bệnh, gân lá rõ và màu xanh tự nhiên cân đối'},
             {'src': '/diseases/healthy/healthy-demo-3.jpg',
              'caption': 'Tán lá lúa sinh trưởng khỏe trong điều kiện dinh dưỡng hợp lý'},
             {'src': '/diseases/healthy/healthy-demo-4.jpg',
              'caption': 'Cận cảnh mô lá lúa nguyên vẹn đối chứng với các mẫu lá nhiễm bệnh'},
             {'src': '/diseases/healthy/healthy-demo-5.jpg',
              'caption': 'Bộ lá lúa đứng thẳng, quang hợp tốt không xuất hiện đốm nấm hay vi '
                         'khuẩn'},
             {'src': '/diseases/healthy/healthy-demo-6.jpg',
              'caption': 'Mẫu lá lúa khỏe mạnh ngoài thực địa dùng làm chuẩn đối chiếu'}],
  'meta': {'pathogen_type': 'Không có tác nhân gây bệnh (Mẫu chuẩn đối chứng)',
           'severity': 'An toàn (Sinh trưởng bình thường)',
           'severity_tone': 'safe',
           'yield_loss': '0% (Tiềm năng đạt năng suất tối đa của giống)',
           'affected_parts': 'Phiến lá xanh mướt đồng đều, bẹ lá ôm sát thân, rễ trắng khỏe',
           'peak_stage': 'Duy trì theo dõi phòng ngừa xuyên suốt 4 giai đoạn sinh trưởng',
           'transmission': 'Không áp dụng (chú ý vệ sinh bờ cỏ và nguồn nước để ngăn mầm bệnh xâm '
                           'nhập từ ruộng lân cận)',
           'weather_trigger': 'Nắng ấm chan hòa (25–32°C), biên độ nhiệt ngày đêm hợp lý và thông '
                              'thoáng gió dưới tán',
           'economic_threshold': 'Tuyệt đối KHÔNG phun thuốc BVTV định kỳ tràn lan khi ruộng lúa '
                                 'đang khỏe mạnh để bảo tồn thiên địch tự nhiên (nhện, bọ rùa, ong '
                                 'ký sinh) và tiết kiệm chi phí sản xuất.',
           'active_ingredients': ['Không sử dụng thuốc hóa học khi chưa đến ngưỡng phòng trừ',
                                  'Có thể bổ sung chế phẩm sinh học đối kháng (Trichoderma ủ rơm '
                                  'rạ đầu vụ, Bacillus subtilis)',
                                  'Phân khoáng trung vi lượng Canxi – Silic giúp gia cố lớp biểu '
                                  'bì lá chống nấm tự nhiên'],
           'ipm_nutrition': 'Thực hiện nguyên tắc quản lý dịch hại tổng hợp IPM & "3 Giảm – 3 '
                            'Tăng" / "1 Phải – 5 Giảm": sạ thưa hợp lý, bón đạm theo bảng so màu '
                            'lá lúa (LCC) để lá có màu xanh vừa phải (mức 3–4 trên bảng LCC), '
                            'không xanh lướt bầm đen.',
           'scouting_tips': ['Duy trì thói quen đi thăm đồng định kỳ 3–5 ngày/lần (và ngay sau các '
                             'đợt mưa giông hoặc sáng có sương mù dày) theo đường chéo góc ruộng.',
                             'Lá lúa khỏe tiêu chuẩn đứng thẳng vừa phải (không rũ cong bóng nhẫy '
                             'do dư đạm), màu xanh đồng nhất, sờ vào phiến lá thấy cứng cáp nhờ đủ '
                             'Silic và Kali.',
                             'Quan sát cả phần gốc bẹ sát nước và hệ rễ trắng để đánh giá toàn '
                             'diện sức khỏe cây lúa, vì AI chẩn đoán qua ảnh chủ yếu đánh giá phần '
                             'bộ phận xuất hiện trong khung hình.',
                             'Nếu thấy bất kỳ vết đốm lạ mới chớm ở vài khóm góc ruộng, chụp cận '
                             'cảnh ngay gửi RiceSense để nhận diện sớm.'],
           'differential': [{'compare_slug': 'bakanae-disease',
                             'compare_name': 'Bệnh lúa von giai đoạn mới chớm (Bakanae)',
                             'this_trait': 'Chiều cao các dảnh đồng đều, thân cứng, màu xanh lá mạ '
                                           'cân đối tự nhiên.',
                             'other_trait': 'Một số dảnh vươn cao vọt bất thường gấp rưỡi cây bên '
                                            'cạnh, lá mỏng vàng nhạt.'},
                            {'compare_slug': 'brown-spot',
                             'compare_name': 'Lá thiếu dinh dưỡng chớm Đốm nâu (Brown Spot)',
                             'this_trait': 'Mặt lá sạch nhẵn, gân lá xanh đều từ chóp tới bẹ lá.',
                             'other_trait': 'Lá dưới ngả vàng cam hoặc lấm tấm chấm kim nâu sẫm '
                                            'kèm quầng vàng.'}]}}]
