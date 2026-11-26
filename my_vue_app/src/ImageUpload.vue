<template>
  <el-container>
    <transition name="fade">
      <div v-show="partOneIsVisible" id="partOne">
        <el-header >
          <h2>ホームページ</h2>
        </el-header>
        
          <!-- UI Modify Section -->
        <el-row :gutter="20"  v-loading="loading1" style="margin:30px auto">


          
          <!-- <el-col :span="24">
            <el-steps :active="stepHintActive" process-status="finish" finish-status="success" align-center class="steps-style">
              <el-step title="ステップ1" description="「アップロードする」をクリックして、好きな写真を選択してください"></el-step>
              <el-step title="ステップ2" description="ボタンをクリックして、録音してください"></el-step>
              <el-step title="ステップ3" description="ボタンをクリックして、提出してください"></el-step>
            </el-steps>
          </el-col> -->
          
          <el-col :span="24">
            <!-- <h2>写真をアップロードする</h2> -->

            <!-- 图片上传部分 -->
            <el-row :gutter="20">
              <el-col :span="24">
                <el-upload 
                  action="https://jsonplaceholder.typicode.com/posts/"
                  class="avatar-uploader"
                  list-type="picture-card"
                  :auto-upload="false"
                  :on-remove="handleRemove"
                  :before-remove="beforeRemove"
                  :on-change="handleFileUpload"
                  :on-preview="handlePictureCardPreview"
                  :limit="5"
                  >
                  <el-button type="primary">写真を選択</el-button>
                </el-upload>
              </el-col>
            </el-row>
            <el-row :gutter="20">
                <!-- 显示录音时长 -->
                <el-col :span="24">
                  <div v-if="recordingInterval">
                    録音時間: {{ formatDuration(recordingDuration) }}
                  </div>
                </el-col>
                <br>
            </el-row>

            <!-- 图片和录音展示部分 -->
            <el-col :span="24" v-for="(imageRecord, imageIndex) in imageRecords" :key="imageIndex" style="">

              <el-main class="image-record">
                <img :src="imageRecord.imageURL" alt="Uploaded Image" class="centered-image"/>
                <div class="image-container">
                <el-button type="primary" @click="startRecording(imageIndex)" >録音開始</el-button>
                <el-button type="success" @click="stopRecording(imageIndex)" >録音停止</el-button>
                </div>

                <el-row class="audio-row">
                    <el-col :span="24" v-for="(recording, recordingIndex) in imageRecord.recordings" :key="recordingIndex" class="audio-item-1">
                      {{ '録音' + (recordingIndex + 1)}}
                      <audio :src="recording.url" controls></audio>
                      <el-button type="danger" @click="deleteRecording(imageIndex, recordingIndex)">削除</el-button>          
                    </el-col>
                </el-row>
              </el-main>
            </el-col>
            <el-col>
            <el-button type="success" @click="handleScrollToPartTwo" >次へ</el-button>
            </el-col>
            <div style="margin: auto auto; display:none" >
              <p>キーワード:  {{ backgroundKeywords }}</p>
            </div>        
          </el-col>
          
        </el-row>
      </div>
    </transition>





    <transition name="slide-fade">
      <div v-show="partTwoIsVisible" id="partTwo">
        <!-- 下部分为选择风格的页面 -->
        <el-row  v-loading="loading1" >
          <el-col :span="24">
            <div style="height:700px;">
              <div class="title" style="margin-top:5px">
                <h1>スタイル</h1>
              </div>
              <div style="font-size:20px; margin-top:30px">好きなスタイルを選んでください</div>
                <div class="radio-group">
                  <label class="radio-option" v-for="option in options" :key="option.value" :ref="`option-${option.value}`">
                    <input type="radio" name="option" :value="option.value" v-model="selectedOption" @change="handleRadioChange" hidden>
                    <div class="content-wrapper">
                      <img :src="option.img" alt="" class="option-image">
                      <div class="option-title">{{ option.label }}</div>
                      <div>{{option.content1}}</div>
                      <div>{{option.content2}}</div>
                    </div>
                  </label>

                </div>
                <div>
                  <el-button type="primary" @click="handleScrollToPartOne" >戻る</el-button>  
                  <el-button type="success" @click="uploadImageAndRecording" >提出する</el-button>
                </div>
            </div>
          </el-col>

        </el-row>
      </div>
    </transition>



    <transition name="slide-fade">
    <div v-show="partThreeIsVisible" id="partThree" class="chat-main">
      <!-- 下部分为对话的页面 -->
      <el-row>
      <el-col :span="24">
        <!-- Uploaded Images Display Section -->
        <div>
          <div class="title">
            <h1>会話</h1>
          </div>
          <el-row :gutter="20" id="conversation">
            <el-col :span="13" >
              <div>
                <h3>写真</h3>
                <div class="chat-image-box"  v-loading="loading2">
                  <el-carousel trigger="click" arrow="always" ref="carousel" :loop="false" @change="handleCarouselChange" height="100%">
                    <el-carousel-item v-for="(url, index) in imageUrls" :key="index" >
                      <div class="image-container">
                        <div class="image-actions">
                          <el-button circle @click="deleteShownImage(index)" style="border: none;width:40px; height:40px">
                            <img src="/el-icon-delete.png" alt="Delete" style="width:35px; height:35px"/>
                          </el-button>
                          <el-button circle @click="downloadShownImage(url)" style="border: none; width:40px; height:40px">
                            <img src="/el-icon-download.png" alt="Download" style="width:30px; height:30px"/>
                          </el-button>
                        </div>
                        <el-image :src="url" class="chat-scene-image" fit="contain"></el-image>

                      </div>
                    </el-carousel-item>
                  </el-carousel>
                </div>

                <div>

                  <el-switch
                      v-model="imageSwtich"
                      class="ml-2"
                      :active-text="'新しい画像を生成'"
                      :inactive-text="'生成を停止'"
                      style="--el-switch-on-color: #13ce66; --el-switch-off-color: #ff4949"
                    />
                </div>
                
                <div class="thumbnail-container">
                  <div 
                    class="thumbnail" 
                    v-for="(url, index) in imageUrls" 
                    :key="index" 
                    :class="{ active: activeIndex === index }"
                    @click="goToSlide(index)"
                  >
                    <el-image :src="url" fit="cover"></el-image>
                  </div>
                </div>
                
              </div>

            </el-col>
            <!-- 聊天对话框部分 -->
            <el-col :span="10">
              <div style="width:100%; height:100%; margin-left: 30px;">
                
                <h3>会話</h3>
                <div class="chat-box">
                  <div
                    v-for="msg in chatMessages"
                    :key="msg.id"
                    :class="msg.type === 'system' ? 'message-block-left' : 'message-block-right'"
                  >
                    <div class="message-bubble">
                      <div
                        :class="msg.type === 'system' ? 'system-message' : 'my-message'"
                        @click="playAudio(msg)"
                        style="cursor: pointer;"
                      >
                        <template v-if="msg.showText !== false">
                          🔊 {{ msg.text }}
                        </template>
                        <template v-else>
                          <span class="icon-only">🔊</span>
                        </template>
                      </div>

                      <div class="button-row-wrapper">
                        <el-button
                          type="info"
                          
                          plain
                          @click="msg.showText = !msg.showText"
                        >
                          {{ msg.showText !== false ? '隠す' : '表示' }}
                        </el-button>
                        <el-button
                          v-if="isPlayingMsg(msg)"
                          type="danger"
                          
                          plain
                          @click="stopAudio"
                        >
                          再生停止
                        </el-button>                        
                      </div>
                      <div>

                      </div>
                    </div>
                  </div>
                </div>





                <el-row>
                  <el-col :span="20">

                    <div>
                      <div
                        class="press-space-button-signal"
                        :class="{ recording: isRecording }"
                        @keydown.space.prevent="startRecording"
                        @keyup.space.prevent="stopRecording"
                        tabindex="0"
                      >
                        <span>{{ isSpaceKeydown ? '録音中...' : 'スペースキーを押し続けて録音を開始' }}</span>
                      
                      
                      </div>

                      <!-- 用于显示实时音量波形的 Canvas -->
                      <canvas ref="audioVisualizer" width="600" height="200" hidden></canvas>
                    </div>
                  </el-col>
                  <el-col :span="4">
                    <el-row>
                      <el-button type="primary" @click="handleScrollToPartTwoFromPartThree" style="width: 85px;">戻る</el-button>
                    </el-row>
                    <el-row>
                      <el-button type="danger" style="width: 85px;margin-top:10px" @click="finishChat">終わり</el-button>
                    </el-row>

                  </el-col>
                </el-row>
              </div>
            </el-col>
          </el-row>
        </div>
      </el-col>
      </el-row>
    </div>
    </transition>

    <el-footer>
     <!-- Footer -->
    </el-footer>
  </el-container>
</template>




<script>
// 导入 axios
import axios from 'axios';
import io from 'socket.io-client';
import { ref } from 'vue'


export default {
  data() {
    return {
      dialogImageUrl: null,
      dialogVisible: false,
      message: '',   // 显示上传中
      result: '',    // 显示图片识别后返回来的文字
      imageUrls: [], // 存储生成的图片的URLs,
      activeIndex: 0, // 当前激活的图片索引
      imageURL: null, // 储存上传的图片的url，用于预览
      // isFileSelected: false
      loading1:false,  // 页面1的loading
      loading2:false,  // 页面2的loading
      imageRecognitionResult: null, // 生成的图片的识别关键词
      stepHintActive: 0, //步骤提醒

      partOneIsVisible: true, //控制每一部分的显示
      partTwoIsVisible: true,
      partThreeIsVisible: true,

      isScrolling: false, //是否在滑动

      options:[
        { label: '50年前', value: 1, img: 'blackwhite.jpg', content1: '白黒の写実的なスタイル', content2: '低い彩度、クラシックな感じ' },
        { label: '35年前', value: 2, img: 'brown.jpg', content1: '色調は茶色の写実的なスタイル', content2: '一部カラフル' },
        { label: '15年前', value: 3, img: 'colorful.jpg', content1: 'カラフルな写実的なスタイル', content2: '画面は細かい'},       
      ],
      selectedOption: 1,

      mediaRecorder: null, // 录音实例
      imageRecords: [], // 存储图片及对应的录音信息
      isRecording: false,  // 是否在录音
      audioURLs: [],  // 录音记录
      audioChunks: [],
      recordingDuration: 0, // 录音时长，以秒为单位
      recordingInterval: null, // 保存setInterval的ID
      
      chatRecording: [],  // 用于存对话时的录音
      userMessages: [], // 存储后端返回的识别的用户文字
      systemMessages: [], // 存储AI返回的文字
      // chatMessages: [], // 用于存储所有返回的消息
      chatMessages: [
  {
    id: 1,
    type: 'system',
    text: 'こんにちは、お元気ですか？',
    showText: true  // 控制是否显示文字
  },
  {
    id: 2,
    type: 'user',
    text: '元気です。ありがとうございます。',
    audioUrl: '/uploads/user_audio_001.webm',  // 用户的录音文件路径
    showText: true
  },
  {
    id: 3,
    type: 'system',
    text: '今日は何をしましたか？',
    showText: true
  },
  {
    id: 4,
    type: 'user',
    text: '図書館に行きました。',
    audioUrl: '/uploads/user_audio_002.webm',
    showText: true
  },
  {
    id: 3,
    type: 'system',
    text: '今日は何をしましたか？',
    showText: true
  },
  {
    id: 4,
    type: 'user',
    text: '図書館に行きました。',
    audioUrl: '/uploads/user_audio_002.webm',
    showText: true
  },
  {
    id: 3,
    type: 'system',
    text: '今日は何をしましたか？',
    showText: true
  },
  {
    id: 4,
    type: 'user',
    text: '図書館に行きました。',
    audioUrl: '/uploads/user_audio_002.webm',
    showText: true
  }
],

      chatMediaRecorder: null,  // 是否在录音的标记
      chatAudioChunks: [],
      recordingDurationChat: 0, // 录音时长，以秒为单位
      recordingIntervalChat: null, // 保存setInterval的ID
      currentRecordingId: null, // 存储当前用户录音的ID
      currentSystemMessageId: null, // 存储当前系统信息的ID
      currentAudio: null, // 当前播放的 Audio 对象

      isSpaceKeydown: false, // 用来跟踪空格键是否被按下
      imageSwtich:ref(true), // 跟踪图片开关按钮

      audioContext: null,      // AudioContext 实例
      analyser: null,          // AnalyserNode 实例
      dataArray: null,         // 存储音频数据
      animationId: null,       // 动画ID，用于停止动画
      stream: null,            // 音频流

      optimized_prompt: '', // 存生成的prompt
      conversationHistory: [], // 存之前说过的话


      backgroundKeywords: '', // 识别出的背景关键词
      isBackgroundRecording: false,  // 是否在录音
      
      backgroundRecording: [],    // 储存背景录音
      recordingDurationBackground: 0,  // 录音时间
      recordingIntervalBackground: null,
      backgroundAudioChunks: [],
      backgroundMediaRecorder: null,

      isAnimating: false, // 进度条动画状态
      timeoutIds: [], // 存动画相关的setTimeout ID

      websocket: null, // WebSocket连接
      socket: null,

      recognition: null, // 这是存储语音识别实例
    };
  },
  created() {
    this.connectWebSocket();
  },
  watch:{
    partTwoIsVisible(newVal){
      if (newVal) {
        this.initializePartTwo();
      }
    }
  },
  mounted() {
    // 添加键盘事件监听
    window.addEventListener("keydown", this.handleKeydown);
    window.addEventListener("keyup", this.handleKeyup);
    window.addEventListener('keydown', this.preventSpaceScroll);
    //清空，防止重复绑定
    //  this.socket.off('tts_result');
  },
  beforeUnmount() {
    // 组件销毁时移除键盘事件监听
    window.removeEventListener("keydown", this.handleKeydown);
    window.removeEventListener("keyup", this.handleKeyup);
    window.removeEventListener('keydown', this.preventSpaceScroll);
    // 离开时清理
    this.socket.off('tts_result');
  },
  methods: {
    preventSpaceScroll(e) {
      if (e.code === 'Space' || e.key === ' ') {
        e.preventDefault();
      }
    },

    handleFileUpload(file) {
      // console.log("file: ", file);
      // 创建一个对象 URL 来表示文件
      if (file && file.raw) {
        this.imageURL = URL.createObjectURL(file.raw);

        // 为每个新上传的图片创建一个录音记录对象
        this.imageRecords.push({
          file: file.raw, // 存储实际的文件对象
          imageURL: URL.createObjectURL(file.raw), // 假设您已经有了方法来获取图片URL
          name: file.name, // 存储文件名用于之后比对
          recordings: []
        });
      } else {
        console.error('Invalid file:', file);
      }
      // 当有文件被添加时更新，修改提示信息的显示
      if(this.imageRecords.length > 0){
        this.stepHintActive = 1;
      }

      return false;
    },

    handlePictureCardPreview(uploadFile){
      console.log("uploadFile:",uploadFile);
      this.dialogImageUrl = uploadFile.url;
      this.dialogVisible = true;
    },


    // 第一部分，上传
    uploadImageAndRecording() {   // 上传到后台
      this.loading1 = true;
      this.chatMessages = [];
  
      if (this.imageRecords.length === 0) {
        this.message = 'Please select an image and a recording to upload.';
        this.loading1 = false;
        return;
      }

      // 创建一个新的 FormData 对象
      const formData = new FormData();
      formData.append('style', this.getStyle());

       // 遍历 imageRecords 数组，处理每个图片及其录音
      this.imageRecords.forEach((record) => {
        // 将图片添加到 formData
        formData.append('images', record.file);
        console.log("record_file: ", formData);

        // 准备处理所有录音文件的promise数组
        const audioIds = record.recordings.map(r => r.id);  // 收集 ID
        const audioPromises = record.recordings.map((audio) => {
          return fetch(audio.url)
            .then(response => response.blob())
            .then(blob => new File([blob], audio.name, { type: "audio/webm" }));
        });


        console.log("传输给后台的数据formData: ", formData);


        // 使用Promise.all等待所有的录音文件都被处理完成
        Promise.all(audioPromises).then(audioFiles => {
          // 所有的录音文件都准备好了，添加它们到formData
          audioFiles.forEach(file => {
            formData.append('audios', file);
          });

          formData.append('audio_ids', JSON.stringify(audioIds));  // 添加 ID 数组
          
          // 在发送 formData 前打印其内容
          // for (let [key, value] of formData.entries()) {
          //   console.log(key, value);
          // }
          return axios.post('https://127.0.0.1:8080/api/upload', formData, {
            headers: {
              // 必须设置 'Content-Type': 'multipart/form-data' 
              // 以便后台能够正确解析文件数据
              'Content-Type': 'multipart/form-data'
            }
          });
        })
        .then(response => {
          this.message = response.data.message;
          this.optimized_prompt = response.data.optimized_prompt
          console.log("生成新图片的prompt：", this.optimized_prompt);

          // 用socket生成图片
          this.socket.emit('generate_image', {prompt: this.optimized_prompt, chat_start: response.data.chat_start});
          // this.generateImage(this.optimized_prompt);  //调用图片生成

          // 添加用户说的话
            if (response.data.recording_result) {
              const userMsgId = this.generateId()
              this.chatMessages.push({
                text: response.data.recording_result,
                type: 'user',
                id: userMsgId,
                audio_url:`/recordings/user_audio_${userMsgId}.webm`,
                showText: true
              });
            }          
          // 添加系统问的问题
            if (response.data.system_message) {
              const systemMsgId = this.generateId();
              this.chatMessages.push({
                text: response.data.system_message,
                type: 'system',
                id: systemMsgId,
                audio_url: `/recordings/system_audio_${systemMsgId}.webm`,
                showText: true 
              });
            }
        })
        .catch(error => {
          console.error('Error:', error);
        })
        .finally(() => {
          this.stepHintActive = 3; //提示的最后一步完成

          // 调用 handleScrollToPartThree 来处理页面切换逻辑
          this.handleScrollToPartThree();
        });
      });
    },

    // 切换页面
   handleScrollToPartTwo() {
    console.log("this.imageRecord:", this.imageRecords.length);  
    if (this.imageRecords.length === 0) {
      this.$message({
        message: '画像を選択してください', // 提示用户选择图像
        type: 'warning'
      });
    }
    else {
      this.partOneIsVisible = false;
      this.partTwoIsVisible = true;
      this.$nextTick(() => {
        this.selectedOption = 1; // 当组件挂载后设置默认选项为第二项
        this.scrollToTarget('partTwo');
        
      });      
    }

    },
    handleScrollToPartOne() {
      this.partTwoIsVisible = false;
      this.partOneIsVisible = true;
      this.$nextTick(() => {
        this.scrollToTarget('partOne');
      });
    },

    handleScrollToPartTwoFromPartThree() {
      this.partThreeIsVisible = false;
      this.partTwoIsVisible = true;
      this.$nextTick(() => {
        this.scrollToTarget('partTwo');
      });
    },

    handleScrollToPartThree() {
      this.partTwoIsVisible = false;
      this.partThreeIsVisible = true;
      this.$nextTick(() => {
        this.loading1 = false;
        this.scrollToTarget('partThree');
      });
    },

    scrollToTarget(ID) {
      const element = document.getElementById(ID);
      
      if (element) {
        console.log(`Element found, ID: `, ID);
        this.isScrolling = true;
        // 根据目标元素 ID 进行不同的滚动处理
        if (ID === 'partOne') {
          const viewportHeight = window.innerHeight;   //获取窗口高度
          const elementHeight = element.offsetHeight;  // 获取元素高度
          // 如果元素高度小于视口高度，偏移量设置为0；否则，偏移量设置为元素高度减去视口高度
          // 这样可以确保元素的底边缘在视口的底部
          const offset = elementHeight < viewportHeight ? 0 : elementHeight - viewportHeight;
          window.scrollTo({ top: offset, behavior: 'smooth' });
        } else if (ID === 'partTwo' || ID === 'partThree') {
          const elementTop = element.getBoundingClientRect().top + window.pageYOffset;
          console.log('Element top position:', elementTop);
          window.scrollTo({ top: elementTop, behavior: 'smooth' });
        }

        setTimeout(() => {
          this.isScrolling = false;
        }, 300); // 300 毫秒后改变可见性状态，根据滚动时间调整
      } else {
        console.log(`Element not found: ${ID}`);
      }
    },
    initializePartTwo() {
      this.connectWebSocket();
      this.$nextTick(() => {
        this.handleRadioChange(); // 触发选中效果
      });
    },

    // 获取style
    getStyle(){
      let content = "";
      if(this.selectedOption === 1){
        content = "Black and white realistic style with low saturation and a grainy texture.";
      }
      else if(this.selectedOption === 2){
        content = "Realistic style, primarily in brown tones with some color, featuring detailed imagery.";
      }      
      else if(this.selectedOption === 3){
        content = "Colorful realistic style with detailed imagery and high contrast.";
      }
      return content;
    },

    handleRadioChange() {
      console.log("选项切换到:", this.selectedOption);
        this.$nextTick(() => {
            this.options.forEach(option => {
                let element = this.$refs[`option-${option.value}`][0]; // 使用 ref 获取具体元素
                if (option.value === this.selectedOption) {
                    element.style.backgroundColor = "#84C1FF"; // 设置选中项背景色
                    element.style.border = "0px solid #ccc"
                } else {
                    element.style.backgroundColor = "#fff"; // 重置非选中项背景色
                    element.style.border = "2px solid #ccc";
                }
            });
        });
    },



    // 
    setImageUrls(resultData) {
        this.loading2 = false;
        console.log("resultData: ", resultData)
        console.log("Type of resultData: ", typeof resultData);
        console.log("Is resultData an array? ", Array.isArray(resultData));
        // 提取resultData中的URLs并将其设置到imageUrls属性中
        if (resultData && Array.isArray(resultData)) {
          console.log("正在保存图片")
          resultData.forEach(item => this.imageUrls.push(item));
          // this.imageUrls = resultData.map(item => item.url);
          console.log("imageUrls: ", this.imageUrls)
        }
    },
    // 这是一个轮训逻辑，用于查询后台的图像识别函数的执行状态
    pollForResults(task_id) {
      const interval = 5000; // 设置轮询间隔

      const checkStatus = () => {
          axios.get(`https://127.0.0.1:8080/api/check_status/${task_id}`)
          .then(response => {
              const data = response.data;
              if (data.status === 'completed') {
                  console.log('Task completed:', data.data);
                  this.imageRecognitionResult = data.data;
                  console.log("图片信息更新：", this.imageRecognitionResult);
                  this.loading2 = false;
                  clearInterval(this.polling);
              } else if (data.status === 'failed') {
                  console.error('Task failed:', data.data);
                  clearInterval(this.polling);
              } else {
                  console.log('Task in progress...');
              }
          })
          .catch(error => {
              console.error('Error:', error);
              clearInterval(this.polling); // 如果出错，停止轮询
              this.loading2 = false;      // 更新加载状态
          });
      };
      // 开始轮询
      this.polling = setInterval(checkStatus, interval);
    },


    handlePreview(file) {
      console.log('Preview file:', file);
    },
    handleRemove(file) {
      console.log("file: ", file);
      // 找到要删除的图片记录的索引
      const removedImageIndex = this.imageRecords.findIndex(record => record.name === file.name);
      console.log("index： ",removedImageIndex);


      // 释放所有相关录音资源
      if (removedImageIndex !== -1) {
        this.imageRecords[removedImageIndex].recordings.forEach(recording => {
          URL.revokeObjectURL(recording.url);
        });

        // 删除图片记录
        this.imageRecords.splice(removedImageIndex, 1);

      }

      // console.log("图片列表: ", this.imageRecords);
      // 当有文件被删除时更新，修改提示信息的显示
      if(this.imageRecords < 1){
        this.stepHintActive = 0;
      }
 

      this.isFileSelected = false;
    },
    beforeRemove() {
      return this.$confirm(`削除してもよろしいですか？`)
        .then(() => {
          // 用户确认删除
          return true;
        })
        .catch(() => {
          // 用户取消删除
          return false;
        });
    },


    // 对话录音
    async startRecording(index) {
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        this.mediaRecorder = new MediaRecorder(stream);

        // 初始化录音时长
        this.recordingDuration = 0;
        // 开始一个新的计时器，在停止录音里面停止
        this.recordingInterval = setInterval(() => {
          this.recordingDuration += 1;
        }, 1000); // 每秒更新一次

        this.mediaRecorder.ondataavailable = (event) => {
          this.audioChunks.push(event.data);
        };
        this.mediaRecorder.start();
        console.log("mediaRecorder start!");
        this.isRecording = true;

        // 将停止方法绑定到当前图片索引
        this.mediaRecorder.onstop = () => this.handleStopRecording(index);
         
      } else {
        this.$message.error('Your browser does not support audio recording');
      }
    },
    stopRecording() {
      if(this.mediaRecorder && this.isRecording) {
        this.mediaRecorder.stop();
        this.isRecording = false;
        // 清除计时器
        clearInterval(this.recordingInterval);
        this.recordingInterval = null;
      }
    },

    // 用于格式化显示的时间
    formatDuration(seconds) {
      const minutes = Math.floor(seconds / 60);
      const secs = seconds % 60;
      return `${minutes}:${secs < 10 ? '0' : ''}${secs}`;
    },

    handleStopRecording(index) {
      const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
      const audioURL = URL.createObjectURL(audioBlob);

      // 获取当前日期和时间
      const now = new Date();
      // 格式化为 YYYYMMDD_HHMMSS 的形式
      const timestamp = now.toISOString()
        .replace(/T/, '_') // 替换T分隔符
        .replace(/:/g, '') // 移除时分秒的冒号
        .replace(/\..+/, ''); // 移除毫秒和Z字符

      // 创建带有 URL 和自定义名称的对象
      const audioItem = {
        url: audioURL,
        name: `recording_${timestamp}` 
      };
      this.imageRecords[index].recordings.push(audioItem);
      console.log("图片对应的录音列表：", this.imageRecords[index].recordings);      
      this.audioChunks = [];  // 清除临时录音数据

      // 当有录音时，移动到第三步
      this.stepHintActive = 2;
    },
    // 用于删除特定图片的特定录音
    deleteRecording(imageIndex, recordingIndex) {
      // 获取要删除的录音 URL
      const recordingURL = this.imageRecords[imageIndex].recordings[recordingIndex].url;
      URL.revokeObjectURL(recordingURL);  // 释放 URL 资源
      this.imageRecords[imageIndex].recordings.splice(recordingIndex, 1);  // 从图片记录中移除录音
      
      
      
      // 检查是否有imageRecords项不包含录音
      const isEmptyRecordingPresent = this.imageRecords.some(record => record.recordings.length === 0);
      // 如果存在不包含录音的imageRecords项，则设置stepHintActive为1
      if (isEmptyRecordingPresent) {
        this.stepHintActive = 1;
      }
    
    },
    // 用于清空特定图片的所有录音
    clearRecordings(imageIndex) {
      // 遍历并释放所有录音的 URL 资源
      this.imageRecords[imageIndex].recordings.forEach(recording => {
        URL.revokeObjectURL(recording.url);
      });
      this.imageRecords[imageIndex].recordings = [];   // 清空录音列表

      // 检查是否有imageRecords项不包含录音
      const isEmptyRecordingPresent = this.imageRecords.some(record => record.recordings.length === 0);
      // 如果存在不包含录音的imageRecords项，则设置stepHintActive为1
      if (isEmptyRecordingPresent) {
        this.stepHintActive = 1;
      }
    },
    // 确保在组件销毁时清除计时器以避免潜在的内存泄漏，不需要调用，会自动调用
    beforeDestroy() {
      if (this.recordingInterval) {
        clearInterval(this.recordingInterval);
      }
    },









    ////// 第三部分 对话部分
    handleKeydown(event) {
      if (event.code === "Space" && !this.isSpaceKeydown) { // 防止重复触发
        event.preventDefault(); // 阻止页面滚动
        this.isSpaceKeydown = true;
        this.startChatRecording();

        // 开始录制mp3
        this.startChatRecordingMP3()

        console.log("开始录音！", );
      }
    },
    handleKeyup(event) {
      if (event.code === "Space" && this.isSpaceKeydown) {
        this.isSpaceKeydown = false;

        this.stopChatRecording();
        console.log("结束录音！");
      }
    },


    startRecognitionSafe() {
      if (this.recognition && !this.isRecording) {
        this.recognition.start();
        this.isRecording = true;
        console.log("Speech recognition started safely!");
      } else {
        console.log("Attempted to start recognition, but it is already running or not available.");
      }
    },

    stopRecognitionSafe() {
      if (this.recognition && this.isRecording) {
        this.recognition.stop();
        this.isRecording = false;
        console.log("Speech recognition stopped safely!");
      }
    },
    creatingChatRecord(){
      this.currentRecordingId = this.generateId();
      this.chatMessages.push({
        text: '',
        type: 'user',
        id: this.currentRecordingId,
        showText: true
      }); 

      this.currentSystemMessageId = this.generateId()
      this.chatMessages.push({
        text: '',
        type: 'system',
        id: this.currentSystemMessageId,
        showText: true
      });   
    },
    startChatRecording() {
      this.creatingChatRecord();
      // 在显示出第一段翻译以后，开始显示进度条
      // let systemMessageIndex = this.chatMessages.findIndex(message => message.id === this.currentSystemMessageId);
      // this.startAnimation("......", systemMessageIndex);
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
          console.log("stream:", stream);

          // 初始化 MediaRecorder
          this.mediaRecorder = new MediaRecorder(stream);
          this.recordingDuration = 0;
          // this.isRecording = true;

          // 开始计时器来更新录音时长
          this.recordingInterval = setInterval(() => {
            this.recordingDuration += 1;
          }, 1000);
          

          // 初始化 Web Audio API，用于绘制波形图
          this.audioContext = new AudioContext();
          this.analyser = this.audioContext.createAnalyser();
          const source = this.audioContext.createMediaStreamSource(stream);
          source.connect(this.analyser);

          // 设置 FFT 大小
          this.analyser.fftSize = 256;
          const bufferLength = this.analyser.frequencyBinCount;
          this.dataArray = new Uint8Array(bufferLength);

          console.log("成功设置波形图");


          // 创建一个新的SpeechRecognition实例
          const recognition = new webkitSpeechRecognition() || new SpeechRecognition();
          recognition.lang = 'ja-JP'; // 设置语言     ''    zh-CN
          recognition.continuous = true; // 设置为连续识别模式
          recognition.interimResults = true; // 实时返回识别结果

          recognition.onresult = event => {
            let interimTranscript = '';
            for (var i = event.resultIndex; i < event.results.length; ++i) {
              if (event.results[i].isFinal) {
                let messageIndex = this.chatMessages.findIndex(message => message.id === this.currentRecordingId);
                this.chatMessages[messageIndex].text += event.results[i][0].transcript;
                this.chatMessages[messageIndex].text += '。'
                console.log("finaltranscript: ", this.chatMessages[messageIndex].text);

              } else {
                interimTranscript += event.results[i][0].transcript;
              }
            }
            
            console.log("interimtranscript: ", interimTranscript);
            // this.handleReceivedTranscription({text: transcript});
          };

          recognition.onerror = ()=> {
            console.error("Speech recognition error:", event.error);
            if (this.isRecording) { // 检查是否仍需要继续识别
              this.startRecognitionSafe(); // 重新开始识别
              console.log("Speech recognition restarted!");
            }
          };

          recognition.onend = () => {
            if (this.isRecording) {
              console.log("Speech recognition auto-stopped, restarting...");
              this.startRecognitionSafe(); // 保证不会重复启动
            }
          };
          
          // 保存recognition对象，以便后续操作
          this.recognition = recognition;
          console.log("Speech recognition started!");      

          // 开始录音的逻辑
          this.startRecognitionSafe();

          // 开始绘制波形
          this.drawMovingVisualizer();


        }).catch(error => {
          console.error('Error starting speech recognition:', error);
          this.$message.error('无法开始语音识别');
        });
      } else {
        this.$message.error('您的浏览器不支持语音识别');
      }
    },

    stopChatRecording() {
      clearInterval(this.recognitionRestartInterval);
      this.stopRecognitionSafe();

      if (this.mediaRecorder && this.mediaRecorder.state === 'recording') {
        this.mediaRecorder.stop();  // 停止录音
        console.log("MediaRecorder stoped!");
      }
      console.log("audiochunks",this.audioChunks,this.audioChunks.length)
      
      
      // send text to server
      if (this.socket.connected) {

        let messageIndex = this.chatMessages.findIndex(message => message.id === this.currentRecordingId);
        let finalText = this.chatMessages[messageIndex].text; 
        console.log("final text", this.chatMessages[messageIndex].text);

        let systemMessageIndex = this.chatMessages.findIndex(message => message.id === this.currentSystemMessageId);
        this.stopAnimation();
        this.startAnimation("...", systemMessageIndex);
        setTimeout(() => {
          this.socket.emit('user_chat_message', { text: finalText, 
                                                    style: this.getStyle()});
        }, 2000);
        // store the front two sentences
        this.conversationHistory.push(finalText);
        if(this.conversationHistory.length > 2){
          this.conversationHistory.shift();
        }

      }
    },

    // 录制对话部分的MP3
    startChatRecordingMP3() {
      this.audioChunks = [];

      navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
        this.mediaRecorder = new MediaRecorder(stream);
        this.recordingDuration = 0;
        this.isRecording = true;

        // 开始计时器
        this.recordingInterval = setInterval(() => {
          this.recordingDuration += 1;
        }, 1000);

        // 收集录音数据
        this.mediaRecorder.ondataavailable = (e) => {
          this.audioChunks.push(e.data);
        };


        this.mediaRecorder.onstop = () => {
          if (this.audioChunks && this.audioChunks.length > 0) {
            const blob = new Blob(this.audioChunks, { type: 'audio/webm' });

            const reader = new FileReader();
            reader.onloadend = () => {
              const base64Audio = reader.result.split(',')[1];  // 去掉 "data:audio/webm;base64,"

              this.socket.emit('upload_chat_recording', {
                audio: base64Audio,
                audio_id: this.currentRecordingId
              });

              console.log("✅ 录音已通过 WebSocket 发出");
            };

            reader.onerror = (err) => {
              console.error("❌ FileReader 读取失败", err);
            };

            reader.readAsDataURL(blob);  // ⚠️ 异步触发 onloadend
          } else {
            console.warn("⚠️ audioChunks 是空的，未上传");
          }
        };


        this.mediaRecorder.start();
        console.log("🎤 MediaRecorder started!");
      });

    },


    // 连接azure播放系统文字
    async playAudio(msg) {
      // console.log("系统语音：",msg.audio_url)
      if(msg.type == 'system' && msg.audio_url == null){
        // 用文字去生成语音
        this.socket.emit('request_tts', {
          id: msg.id,
          text: msg.text,
          type: 'system'
        })
        return
      }
      // console.log(this.currentAudio)
      if (this.currentAudio) {
        const isSame = this.currentAudio.src === msg.audio_url;
        const isPlaying = this.currentAudio.currentTime > 0 &&
                          !this.currentAudio.paused &&
                          !this.currentAudio.ended &&
                          this.currentAudio.readyState > this.currentAudio.HAVE_CURRENT_DATA;

        if (isSame && isPlaying) {
          return; // 避免重复播放
        }

        this.currentAudio.pause();
        this.currentAudio.currentTime = 0;
      }

      const audio = new Audio(msg.audio_url);
      this.currentAudio = audio;
      try {
        await audio.play();
        console.log("🔊 播放语音成功");
      } catch (err) {
        console.error("❌ 系统播放失败", err);
      }
      audio.onended = () => {
        this.currentAudio = null;
      };
    },


    stopAudio() {
      if (this.currentAudio) {
        this.currentAudio.pause();
        this.currentAudio.currentTime = 0;
        this.currentAudio = null;
        console.log("⏹️ 已手动停止语音播放");
      }
    },
    isPlayingMsg(msg) {
      return (
        this.currentAudio &&
        this.currentAudio.src === msg.audio_url &&
        !this.currentAudio.paused &&
        !this.currentAudio.ended
      );
    },



 // 绘制移动的波形图
    drawMovingVisualizer() {
      const canvas = this.$refs.audioVisualizer;
      const canvasCtx = canvas.getContext("2d");
      const WIDTH = canvas.width;
      const HEIGHT = canvas.height;

      // 每帧偏移一定量，让波形看起来向左移动
      const speed = 2; // 移动速度，可以调整以控制波形移动速度

      const draw = () => {
        this.animationId = requestAnimationFrame(draw);

        this.analyser.getByteTimeDomainData(this.dataArray);

        canvasCtx.clearRect(0, 0, WIDTH, HEIGHT); // 清空画布

        // 设置波形的样式
        canvasCtx.lineWidth = 5;
        canvasCtx.strokeStyle = 'rgb(0, 123, 255)'; // 使用蓝色的平滑波形

        canvasCtx.beginPath();

        const sliceWidth = WIDTH / this.dataArray.length;
        let x = this.offsetX; // 每帧改变 x 的起点，实现波形向左移动

        for (let i = 0; i < this.dataArray.length; i++) {
          const v = this.dataArray[i] / 128.0;
          const y = (v * HEIGHT) / 2;

          if (i === 0) {
            canvasCtx.moveTo(x, y);
          } else {
            canvasCtx.lineTo(x, y);
          }

          x += sliceWidth;
        }

        canvasCtx.lineTo(WIDTH, HEIGHT / 2);
        canvasCtx.stroke();

        // 更新偏移量
        this.offsetX -= speed;

        // 如果波形超出了左边界，重置偏移量
        if (this.offsetX <= -WIDTH) {
          this.offsetX = 0;
        }
      };

      draw(); // 开始绘制
    },


    /////进度条动画
    startAnimation(fullText, messageIndex){
      this.isAnimating = true;
      this.animateText(fullText, messageIndex, 0);
    },
    animateText(fullText, messageIndex, start) {
      this.chatMessages[messageIndex].text = []; // 清空之前的文本，准备动画显示新文本

      let displayText = '';
      fullText.split('').forEach((char, index) => {
        let timeoutId = setTimeout(() => {
          if (!this.isAnimating) return;  // 再次检查，确保在动画过程中可以随时停止
          displayText += char;  // 累加字符
          this.chatMessages[messageIndex].text = displayText; // 更新对应消息的文本

          // 当完成一次完整的动画后，递归重新开始
          if (index === fullText.length - 1) {
            let endTimeoutId = setTimeout(() => {
              this.chatMessages[messageIndex].text = '';  // 清空文本重新开始
              if (this.isAnimating) this.animateText(fullText, messageIndex, 0);  // 递归调用
            }, 1000); // 等待1秒后重新开始动画
            this.timeoutIds.push(endTimeoutId); // 保存结束动画的setTimeout ID
          }
          
        }, start + index * 200); // 每个字符延迟100毫秒显示，产生打字机效果
        this.timeoutIds.push(timeoutId); // 保存每个字符动画的setTimeout ID
      });
    },
    stopAnimation() {
      this.isAnimating = false;  // 设置动画状态为停止
      this.timeoutIds.forEach(id => clearTimeout(id)); // 清除所有动画的setTimeout
      this.timeoutIds = []; // 清空setTimeout ID列表
      // 仅清空系统消息的文本
      this.chatMessages.forEach(message => {
        if (message.id === this.currentSystemMessageId) {
          message.text = '';
        }
      });
    },



    // 图片展示部分
    // 删除图片
    deleteShownImage(index) {
      const filename = this.imageUrls[index].split('/').pop();
      this.imageUrls.splice(index, 1);
      this.socket.emit('delete_image', {filename});

    },
    // 下载图片
    downloadShownImage(actualUrl) {
      fetch(actualUrl)
        .then(response => {
          if (!response.ok) throw new Error('Network error');
          return response.blob();
        })
        .then(blob => {
          const blobUrl = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.style.display = 'none';
          a.href = blobUrl;
          a.download = actualUrl.split('/').pop() || 'download.png';
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          window.URL.revokeObjectURL(blobUrl);
        })
        .catch(e => console.error('下载失败:', e));
    },

    // 缩略图
    handleCarouselChange(index) {
      this.activeIndex = index;
    },
    goToSlide(index) {
      this.activeIndex = index;
      this.$nextTick(() => {
        if (this.$refs.carousel) {
          this.$refs.carousel.setActiveItem(index);
        }
      });
    },



    // 结束会话，存储本次的明信片
    finishChat(){
      console.log("结束对话");
      this.socket.emit('finish_chat', {}, (response) => {
        console.log("Received finish_chat response:", response);
        response.files.forEach((file, index) => {
          console.log("下载的文件地址：", file);
          setTimeout(() => {
            const link = document.createElement('a');   // 创建一个隐藏的<a>标签来触发下载
            link.href = file;  // 这里使用的是完整的URL
            
            link.download = file.split('/').pop();    // 设置下载的文件名
            link.style.display = 'none';  // 确保这个元素是隐藏的
            
            document.body.appendChild(link);    // 将<a>标签添加到文档中
            
            link.click();   // 触发点击事件，自动下载文件
            
            document.body.removeChild(link);    // 下载完成后移除标签

          }, index * 500);

        });
      });

    },





    // 这里是获取背景信息的部分
    startBackgroundRecording() {
      this.isBackgroundRecording = true;
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
          this.backgroundMediaRecorder = new MediaRecorder(stream);
          this.backgroundAudioChunks = [];

          this.backgroundMediaRecorder.ondataavailable = event => {
            this.backgroundAudioChunks.push(event.data);
          };
          this.backgroundMediaRecorder.start();
          console.log("Background mediaRecorder start!");

          this.recordingDurationBackground = 0;
          this.recordingIntervalBackground = setInterval(() => {
            this.recordingDurationBackground += 1;
          }, 1000);

          this.backgroundMediaRecorder.onstop = () => this.handleStopBackgroundRecording();

        }).catch(error => {
          console.error('Error starting background recording:', error);
          this.$message.error('Unable to start recording');
        });
      } else {
        this.$message.error('Your browser does not support audio recording');
      }
    },

    stopBackgroundRecording() {
      if(this.backgroundMediaRecorder && this.isBackgroundRecording) {
        this.backgroundMediaRecorder.stop();
        this.isBackgroundRecording = false;
        clearInterval(this.recordingIntervalBackground);
        this.recordingIntervalBackground = null;
      }
    },

    handleStopBackgroundRecording() {
      console.log("Background mediaRecorder stop!");

      const backgroundAudioBlob = new Blob(this.backgroundAudioChunks, { type: 'audio/webm' });
      const backgroundAudioURL = URL.createObjectURL(backgroundAudioBlob);

      const now = new Date();
      const timestamp = now.toISOString()
        .replace(/T/, '_')
        .replace(/:/g, '')
        .replace(/\..+/, '');

      const audioItem = {
        url: backgroundAudioURL,
        name: `recording_${timestamp}`
      };
      this.backgroundRecording.push(audioItem);
      this.backgroundAudioChunks = [];

      console.log("Background recording list:", this.backgroundRecording);
    },
    deleteBackgroundRecording(recordingIndex) {
      // Logic to delete a recording from the backgroundRecording array
      const recordingURL = this.backgroundRecording[recordingIndex].url;
      URL.revokeObjectURL(recordingURL); // Release the URL resource
      this.backgroundRecording.splice(recordingIndex, 1); // Remove the recording from the list
    },
    submitBackgroundRecording() {
      // 创建 FormData
      const formData = new FormData();
      
      // 准备处理所有录音文件的promise数组
      const audioPromises = this.backgroundRecording.map((audio) => {
        return fetch(audio.url)
          .then(response => response.blob())
          .then(blob => new File([blob], audio.name, { type: "audio/webm" }));
      });

      // 使用Promise.all等待所有的录音文件都被处理完成
      Promise.all(audioPromises).then(audioFiles => {
        // 所有的录音文件都准备好了，添加它们到formData
        audioFiles.forEach(file => {
          console.log("每一步的audio: ", file);
          formData.append('audios', file);
        });
        console.log("传输给后台的背景录音: ", formData);
        
        // 发送请求到服务器
        return axios.post('https://127.0.0.1:8080/api/submitBackground', formData);
      })
      .then(response => {
            console.log(response.data.message);
      })
      .catch(error => {
            console.error('Error submitting background recording:', error);
      });

      // 清空录音列表
      // this.backgroundRecording = [];
    },

    // 生成唯一ID的方法
    generateId() {
      return Date.now() + Math.random();
    },








    // WebSocket部分
  connectWebSocket() {

    // 初始化Socket.IO连接
    this.socket = io('https://127.0.0.1:8080');

    this.socket.on('connect', () => {
      console.log('Connected to the server');
    });

    this.socket.on('message', (data) => {
      console.log('Received message:', data);
    });

    this.socket.on('disconnect', () => {
      console.log('Disconnected from the server');
    });

    this.socket.on('error', (error) => {
      console.error('Connection failed:', error);
    });


    this.socket.on('chat_result', (data) => {
      console.log("data:",data);
      
      let messageIndex = this.chatMessages.findIndex(message => message.id === this.currentSystemMessageId);
      this.stopAnimation();
      this.chatMessages[messageIndex].text = data.text; // 更新系统问的问题
      console.log(this.chatMessages)


      this.socket.emit('request_tts', {
        id: this.currentSystemMessageId,
        text: data.text,
        type: 'system'
      });
      console.log("🟢 request_tts emit:", new Date().toISOString());

      setTimeout(() => {
        console.log("🟡 setTimeout triggered at:", new Date().toISOString());
        const userMessage = this.chatMessages.find(msg => msg.id === this.currentRecordingId);
        if (userMessage) userMessage.text = data.improved_text;
        

        if(data.flag == 'Image update needed.' && this.imageSwtich == true){    // 如果后台获取到的flag是需要更新图片
          this.socket.emit('generate_image', {prompt: data.optimized_prompt, chat_start: data.chat_start}); // 这里用的是后台返回来的重新生成的本次的prompt
          console.log("这里要更新图片了！历史对话内容总结：", this.conversationHistory);
        }
        else{
          console.log("没有更新图片。");
        }
      }, 0);  // 不是真的延迟，只是推到下一个 event loop
    });


    this.socket.on('generate_image_result', (data) => {
      console.log("生成图片！！", data);
      if (!data.image || data.image.length === 0) {
        // 当没有图片时，显示提示或占位符
        console.log("没有成功生成图片！");
      } else {
        // Keep completed in-flight images in sync with the export registry.
        this.setImageUrls(data.image);
      }
    });

    this.socket.on('improve_sentences_result', (data) => {
      console.log("这里是修改后的语音内容:", data.text);
      let messageIndex = this.chatMessages.findIndex(message => message.id === this.currentRecordingId);
      this.chatMessages[messageIndex].text = data.text; // 更新消息内容
    });

    this.socket.on('upload_recording_result', (data) => {
      if (data.success) {
        // 你可以把路径赋值给 chatMessage 里的 audio_url
        const msg = this.chatMessages.find(m => m.id === data.id);
        if (msg) {
          msg.audio_url = data.path;
        }
      } else {
        console.error("❌ 用户录音上传失败", data.error);
        this.$message.error("音声ファイルのアップロードに失敗しました");
      }
    });

// console.log("🧩 socket 绑定 tts_result");
    this.socket.on('tts_result', (data) => {
      console.log("🟡 收到 tts_result 时间", new Date().toISOString());
      const msg = this.chatMessages.find(m => m.id === data.id);
      if (msg && msg.audio_url == null) {
        msg.audio_url = data.audio_url;
        // 👇 直接调用统一播放函数
        this.playAudio(msg);
      }
    });
  }   
  }
};
</script>

<style src="./style.css">
</style>